import random
from goanalyzer.instrument import extract_assertions, make_variants, instrument, literal_kind, observed_literal

SRC = '''
package p;
import junit.framework.TestCase;
public class XTest extends TestCase {
  public void testA() {
    String r = X.f("a");
    assertEquals("b", r);
    assertEquals("msg", 3, X.g(2));
    assertTrue(X.h());
    assertNull(X.n());
    java.util.Iterator it = null;
    assertEquals("q", it.next());
  }
}'''


def test_extract():
    a = extract_assertions(SRC, "p.XTest", {"testA"})
    assert [x.kind for x in a] == ["assertEquals", "assertEquals", "assertTrue", "assertNull", "assertEquals"]
    assert a[0].traced_from == 'X.f("a")' and a[0].qualified_calls == ["X.f/1"]
    assert a[1].message == '"msg"' and a[1].expected == "3"
    assert a[4].side_effect_risk  # it.next() must not be re-evaluated by variants


def test_variants_and_instrumentation():
    a = extract_assertions(SRC, "p.XTest", {"testA"})
    obs = {a[0].id: ("F", "S:c"), a[1].id: ("P", ""), a[2].id: ("F", ""), a[3].id: ("P", "")}
    v = make_variants(a, obs, random.Random(0))
    kinds = {(x.parent, x.variant) for x, _ in v}
    assert (a[0].id, "obs") in kinds and (a[2].id, "obs") in kinds and (a[3].id, "flip") in kinds
    assert not any(x.parent == a[4].id for x, _ in v)
    obs_stmt = next(s for x, s in v if x.parent == a[0].id and x.variant == "obs")
    assert obs_stmt == 'assertEquals("c", r);'
    flip = next(s for x, s in v if x.variant == "flip")
    assert flip.startswith("org.junit.Assert.assertNotNull(")
    out = instrument(SRC, a, v)
    assert out.count("GORec.begin") == len(a) + len(v)


def test_literals():
    assert literal_kind('"x"') == "str" and literal_kind("12L") == "int" and literal_kind("1.5d") == "float"
    from goanalyzer.instrument import Assertion
    a = Assertion("i", "c", "m", 1, "assertEquals", "", expected="10L")
    assert observed_literal(a, "V:11") == "11L"
