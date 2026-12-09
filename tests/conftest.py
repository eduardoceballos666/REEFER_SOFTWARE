import pytest

from reefer_predict.simulate import simulate_dataset


@pytest.fixture(scope="session")
def sim_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("sim")
    simulate_dataset(d, n_containers=36, seed=3)
    return d
