from pathlib import Path
from textwrap import dedent

import pytest
from pytest_regressions.file_regression import FileRegressionFixture

from pixi_devenv.error import DevEnvError
from pixi_devenv.update import update_pixi_config
from tests.devenv_tester import DevEnvTester


def test_basic_update(devenv_tester: DevEnvTester, file_regression: FileRegressionFixture) -> None:
    devenv_tester.write_devenv(
        "bootstrap",
        """
        [devenv]
        channels = ["channel1", "channel2"]
        platforms = ["linux-64"]
        
        [devenv.env-vars]
        PYTHONPATH = ["${{ devenv_project_dir }}/src"]
        LD_LIBRARY_PATH = ["$CONDA_PREFIX/lib"]
        MYUSER = "$USER"
        MODE = "source"
        
        [devenv.dependencies]
        boltons = "24.0"

        [devenv.pypi-dependencies]
        attrs = "25.0"
        
        [devenv.target.unix]
        dependencies = { flock = "*" }
        env-vars = { FLOCK_MODE = "std", MYPYPATH = ["${{ devenv_project_dir }}/typing"] }
        
        [devenv.constraints]
        pyqt = ">=5.15"

        [devenv.feature.py310]
        dependencies = { python = "3.10.*", typing_extensions = "*" }
        env-vars = { CONDA_PY = "310" }
        
        [devenv.feature.py312]
        dependencies = { python = "3.12.*" }
        env-vars = { CONDA_PY = "312" }
        """,
    )
    devenv_tester.write_devenv(
        "a",
        """
        devenv.upstream = ["../bootstrap"]
        
        [devenv.env-vars]
        PYTHONPATH = ["${{ devenv_project_dir }}/src"]
        MODE = "package"

        [devenv.dependencies]
        boltons = ">=24.2"      
        pyqt = { version="*", channel="conda-forge" }      
        """,
    )

    devenv_tester.write_devenv(
        "b",
        """
        devenv.upstream = ["../a"]
        
        [devenv.env-vars]
        PYTHONPATH = ["${{ devenv_project_dir }}/src"]

        [devenv.dependencies]
        numpy = ">=2.0"
        
        [devenv.feature.py310.dependencies]
        
        [devenv.feature.py312.dependencies]      
        """,
    )

    pixi = devenv_tester.write_pixi(
        "b",
        dedent("""
        [workspace]
        name = "some project"
        channels = ["conda-forge"]
                
        [environments]
        default = ["py310"]
        
        [dependencies]  # This will be overwritten
        foo = "*"
        """),
    )

    update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))


def test_exclude_newer_exemptions_update(
    devenv_tester: DevEnvTester, file_regression: FileRegressionFixture
) -> None:
    """Test that exemptions turn the workspace `exclude-newer` into a table, replacing a stale scalar, and
    write `[workspace.pypi-exclude-newer]`."""
    devenv_tester.write_devenv(
        "bootstrap",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "7d"

        [devenv.exclude-newer-exemptions]
        deps = "*"

        [devenv.pypi-exclude-newer-exemptions]
        some-internal-package = "*"
        """,
    )
    devenv_tester.write_devenv(
        "a",
        """
        devenv.upstream = ["../bootstrap"]
        """,
    )

    pixi = devenv_tester.write_pixi(
        "a",
        dedent("""
        [workspace]
        name = "some project"
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "2025-01-01" # Managed by devenv

        [environments]
        default = []
        """),
    )

    assert update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))
    assert not update_pixi_config(pixi.parent)


def test_pypi_exclude_newer_exemptions_update(
    devenv_tester: DevEnvTester, file_regression: FileRegressionFixture
) -> None:
    """Test that PyPI exemptions alone leave `exclude-newer` a scalar, keep a PyPI cutoff set directly in
    `pixi.toml`, and leave no blank line at the end when `[workspace]` is the last table."""
    devenv_tester.write_devenv(
        "a",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "7d"

        [devenv.pypi-exclude-newer-exemptions]
        some-internal-package = "*"
        """,
    )
    pixi = devenv_tester.write_pixi(
        "a",
        dedent("""
        [workspace]
        name = "some project"

        [workspace.pypi-exclude-newer]
        cutoff = "3d"
        """),
    )

    assert update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))
    assert not update_pixi_config(pixi.parent)


def test_exclude_newer_exemptions_require_cutoff(devenv_tester: DevEnvTester) -> None:
    """pixi refuses to load conda exemptions without a cutoff, so they are rejected up front."""
    devenv_tester.write_devenv(
        "a",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]

        [devenv.exclude-newer-exemptions]
        deps = "*"
        """,
    )
    pixi = devenv_tester.write_pixi("a", '[workspace]\nname = "some project"\n')

    with pytest.raises(DevEnvError, match="requires devenv.exclude-newer"):
        update_pixi_config(pixi.parent)


def test_exclude_newer_overrides_in_upstream_error(devenv_tester: DevEnvTester) -> None:
    """The overrides of pixi-devenv 1.1 in an upstream project are reported with that project's file."""
    devenv_tester.write_devenv(
        "bootstrap",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]

        [devenv.exclude-newer-overrides]
        deps = "0d"
        """,
    )
    devenv_tester.write_devenv(
        "a",
        """
        devenv.upstream = ["../bootstrap"]
        """,
    )
    pixi = devenv_tester.write_pixi("a", '[workspace]\nname = "some project"\n')

    with pytest.raises(DevEnvError, match="no longer supported") as excinfo:
        update_pixi_config(pixi.parent)
    assert str(Path("bootstrap/pixi.devenv.toml")) in str(excinfo.value)


def test_exclude_newer_exemptions_removed_update(
    devenv_tester: DevEnvTester, file_regression: FileRegressionFixture
) -> None:
    """Test that once the exemptions are gone, `exclude-newer` goes back to a scalar laid out like the
    other managed fields, and `[workspace.pypi-exclude-newer]` is removed."""
    devenv_tester.write_devenv(
        "a",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "7d"

        [devenv.exclude-newer-exemptions]
        deps = "*"

        [devenv.pypi-exclude-newer-exemptions]
        some-internal-package = "*"
        """,
    )
    pixi = devenv_tester.write_pixi(
        "a",
        dedent("""
        [workspace]
        name = "some project"

        [environments]
        default = []
        """),
    )
    update_pixi_config(pixi.parent)

    devenv_tester.write_devenv(
        "a",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "7d"
        """,
    )
    update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))


def test_exclude_newer_update(devenv_tester: DevEnvTester, file_regression: FileRegressionFixture) -> None:
    """Test that exclude-newer is written to the workspace section of pixi.toml."""
    devenv_tester.write_devenv(
        "bootstrap",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "7d"

        [devenv.dependencies]
        boltons = "24.0"
        """,
    )
    devenv_tester.write_devenv(
        "a",
        """
        devenv.upstream = ["../bootstrap"]
        """,
    )

    pixi = devenv_tester.write_pixi(
        "a",
        dedent("""
        [workspace]
        name = "some project"
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        """),
    )

    update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))


def test_deprecated_exclude_newer_tables_removed_on_update(
    devenv_tester: DevEnvTester, file_regression: FileRegressionFixture
) -> None:
    """Test that a stale `exclude-newer` field is removed from `pixi.toml` once it is no longer set in
    `pixi.devenv.toml`, along with the deprecated `[exclude-newer]`/`[pypi-exclude-newer]` tables written
    by pixi-devenv 1.1."""
    devenv_tester.write_devenv(
        "bootstrap",
        """
        [devenv]
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        """,
    )
    devenv_tester.write_devenv(
        "a",
        """
        devenv.upstream = ["../bootstrap"]
        """,
    )

    pixi = devenv_tester.write_pixi(
        "a",
        dedent("""
        [workspace]
        name = "some project"
        channels = ["conda-forge"]
        platforms = ["linux-64"]
        exclude-newer = "2025-01-01" # Managed by devenv

        [exclude-newer] # Managed by devenv
        deps = "0d" # From: bootstrap

        [pypi-exclude-newer] # Managed by devenv
        some-internal-package = "0d" # From: bootstrap
        """),
    )

    update_pixi_config(pixi.parent)
    file_regression.check(pixi.read_text(encoding="UTF-8"))
