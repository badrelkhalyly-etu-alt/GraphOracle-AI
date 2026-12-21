import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import adapter as A  # noqa: E402

SRC = """
package p;
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Assertions;
class FooTest {
  @Test void m() {
    Foo f = new Foo();
    assertThat(f.size()).isEqualTo(3);
    assertThat(f.name()).as("name").isNull();
    Assertions.assertEquals(2, f.count());
    assertThat(f.items()).contains("a");
  }
}
"""


def test_test_name_key():
    assert A.test_name_key("shouldWork()") == "shouldWork"
    assert A.test_name_key("test[src/x.yml]") == "test"


def test_extract_all_normalises_assertj_and_junit5():
    asserts = A.extract_all(SRC, "p.FooTest", "m")
    kinds = [(a.kind, a.style) for a in asserts]
    assert ("assertEquals", "assertj") in kinds
    assert ("assertNull", "assertj") in kinds
    assert ("assertEquals", "junit5-qualified") in kinds
    assert ("assertThat.contains", "assertj") in kinds
    assert [a.id for a in asserts] == ["m@1", "m@2", "m@3", "m@4"]
    first = asserts[0]
    assert first.expected == "3" and first.actual == "f.size()"


def test_locate_failing_requires_unique_match():
    asserts = A.extract_all(SRC, "p.FooTest", "m")
    k, why = A.locate_failing(asserts, "expected: <3> but was: <4>")
    assert k == 0, why
    k, why = A.locate_failing(asserts, "boom")
    assert k is None


def test_straight_line():
    assert A.straight_line("int a = 1; assertEquals(1, a);")
    assert not A.straight_line("for (int i : xs) { assertTrue(i > 0); }")
