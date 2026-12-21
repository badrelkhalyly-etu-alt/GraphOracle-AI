"""Control/data dependences and assertion slices on hand-checked fixtures."""
from goanalyzer.cfg import cfg_from_source
from goanalyzer.parse import find_methods
from goanalyzer.slicing import analyse, backward_slice, slice_features

SRC = """class S {
  int f(int x, int y) {
    int a = 0;
    int b = y;
    if (x > 0) {
      a = 1;
    }
    return a;
  }
}"""


def deps():
    g = cfg_from_source(SRC, "f")
    return g, analyse(g, ["x", "y"])


def node(g, prefix):
    return next(n.id for n in g.nodes if n.label.startswith(prefix))


def test_control_dependence():
    g, d = deps()
    assert node(g, "if") in d.cd[node(g, "a = 1")]
    assert not d.cd[node(g, "return")]          # return post-dominates the branch


def test_data_dependence_reaching_definitions():
    g, d = deps()
    ret = node(g, "return")
    assert {node(g, "int a = 0"), node(g, "a = 1")} <= d.dd[ret]


def test_slice_excludes_irrelevant_statement():
    g, d = deps()
    sl = backward_slice(d, {node(g, "return")})
    assert node(g, "int b = y") not in sl          # b never influences the returned value
    assert node(g, "if") in sl and node(g, "a = 1") in sl


def test_slice_features_boundary_argument():
    inst = {"method_source": SRC.split("\n", 1)[1].rsplit("}", 1)[0], "focal": {"start_line": 2, "method": "f"},
            "actual": "s.f(0, 5)", "coverage": {}}
    f = slice_features(inst)
    assert f["d_boundary_arg_in_pred"] == 1.0 and f["d_params_in_preds"] == 0.5
    assert 0 < f["s_size"] < 1
