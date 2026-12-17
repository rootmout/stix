# stix v0.2.0, 2026-12-17 : libellés du bout XT30 demandés par l'utilisateur.
#  en-têtes : « BUS » (au lieu de « 48V ») et « LEDs » (au lieu de « 12V LED ») ;
#  à gauche du bus, « +48V » (haut) et « GND » (bas) verticaux, au lieu de « + » / « - » ; « +12V » / « GND » des LED inchangés.
# Usage : <python KiCad> v020_silk4.py <carte>   (KiCad fermé)
import sys, pcbnew
B = sys.argv[1]; b = pcbnew.LoadBoard(B)
M, T = pcbnew.FromMM, pcbnew.ToMM
end = lambda d: isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS and T(d.GetPosition().x) > 240
t = {d.GetText(): d for d in b.GetDrawings() if end(d)}
t['48V'].SetText('BUS'); t['12V LED'].SetText('LEDs')
ref = t['+12V']                                  # libellé vertical du groupe LED, même style
for old, new, y in (('+', '+48V', 105.1), ('-', 'GND', 110.5)):
    n = ref.Duplicate(); n.SetText(new); n.SetPosition(pcbnew.VECTOR2I(M(241.75), M(y))); b.Add(n)
    r = n.GetBoundingBox(); print(new, [round(T(v), 2) for v in (r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())])
    b.Delete(t[old])
pcbnew.SaveBoard(B, b)
