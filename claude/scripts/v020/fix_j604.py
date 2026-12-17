import pcbnew, sys
B=sys.argv[1]; b=pcbnew.LoadBoard(B)
old=b.FindFootprintByReference('J604')
lib='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/TestPoint.pretty'
nf=pcbnew.FootprintLoad(lib,'TestPoint_Pad_2.0x2.0mm')
nf.SetFPID(old.GetFPID()); nf.SetPosition(old.GetPosition()); nf.SetOrientation(old.GetOrientation())
nf.SetReference('J604'); nf.SetValue(old.GetValue()); nf.SetPath(old.GetPath())
nf.SetSheetname(old.GetSheetname()); nf.SetSheetfile(old.GetSheetfile())
for fld in old.GetFields():
    if fld.GetName() not in ('Reference','Value','Footprint'):
        nf.SetField(fld.GetName(), fld.GetText())
for fld in nf.GetFields():
    if fld.GetName() not in ('Reference',): fld.SetVisible(False)
nf.Reference().SetVisible(False)
nf.SetExcludedFromBOM(old.IsExcludedFromBOM()); nf.SetBoardOnly(old.IsBoardOnly()); nf.SetExcludedFromPosFiles(old.IsExcludedFromPosFiles())
nf.SetAttributes(old.GetAttributes())
net=[p.GetNet() for p in old.Pads()][0]
b.Add(nf)
for p in nf.Pads(): p.SetNet(net)
b.Delete(old)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B,b); print('J604 remplacé')
