import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "experiments")]
from build_dataset import SourceIndex  # noqa: E402
from goanalyzer.resolve import TypeAwareResolver  # noqa: E402

SRC = {
    "p/Parser.java": """package p;
public class Parser extends BaseParser {
  public CommandLine parse(Options o, String[] args) { return new CommandLine(); }
  public CommandLine parse(Options o, String[] args, boolean stop) { return new CommandLine(); }
}""",
    "p/BaseParser.java": """package p;
public abstract class BaseParser { public void setStrict(boolean b) { } public int depth() { return 1; } }""",
    "p/CommandLine.java": """package p;
public class CommandLine {
  public String getOptionValue(String opt) { return null; }
  public String getOptionValue(char opt) { return null; }
  public boolean hasOption(String opt) { return false; }
}""",
    "p/Options.java": "package p;\npublic class Options { public Options() { } }",
}
TEST = """package p;
import org.junit.Test;
public class ApplicationTest {
  private Parser parser = new Parser();
  @Test public void testX() throws Exception {
    Options options = new Options();
    CommandLine cl = parser.parse(options, new String[] {"-a"});
    assertEquals("x", cl.getOptionValue("a"));
    assertTrue(parser.parse(options, new String[0], true).hasOption("b"));
    assertEquals(1, parser.depth());
    assertEquals('c', helper());
  }
}"""


def _resolver(tmp_path):
    for rel, s in SRC.items():
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s)
    return TypeAwareResolver(SourceIndex(tmp_path))


def test_local_variable_receiver_and_overload(tmp_path):
    r = _resolver(tmp_path)
    p, m, how = r.resolve('cl.getOptionValue("a")', TEST, "testX", TEST.index('assertEquals("x"'))
    assert m is not None and m.name == "getOptionValue" and "String" in m.params and how == "type-aware"


def test_field_receiver_and_return_type_chain(tmp_path):
    r = _resolver(tmp_path)
    p, m, _ = r.resolve('parser.parse(options, new String[0], true).hasOption("b")', TEST, "testX",
                        TEST.index("assertTrue"))
    assert m.name == "hasOption" and p.stem == "CommandLine"


def test_superclass_lookup(tmp_path):
    r = _resolver(tmp_path)
    p, m, _ = r.resolve("parser.depth()", TEST, "testX", TEST.index("assertEquals(1"))
    assert m.name == "depth" and p.stem == "BaseParser"


def test_unqualified_helper_is_not_resolved(tmp_path):
    r = _resolver(tmp_path)
    p, m, how = r.resolve("helper()", TEST, "testX", TEST.index("assertEquals('c'"))
    assert m is None and how.startswith("unresolved")
