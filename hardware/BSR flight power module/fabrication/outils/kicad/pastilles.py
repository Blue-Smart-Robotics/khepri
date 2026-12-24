import pcbnew, sys
R="/home/claude/khepri/hardware/BSR flight power module/"
mm=pcbnew.ToMM
b=pcbnew.LoadBoard(R+"bsr_drive_instrument/bsr_drive_instrument.kicad_pcb")
for r in ("C11","C12","C18"):
    f=b.FindFootprintByReference(r); print(r,f.GetFPIDAsString(),f.GetOrientationDegrees(),[(p.GetNumber(),round(mm(p.GetFPRelativePosition().x),2),round(mm(p.GetFPRelativePosition().y),2),round(mm(p.GetSize(pcbnew.F_Cu).x),2),round(mm(p.GetSize(pcbnew.F_Cu).y),2)) for p in f.Pads()],[m.m_Filename.split("/")[-1] for m in f.Models()], "pos",round(mm(f.GetPosition().x),1),round(mm(f.GetPosition().y),1))
for lib,n in (("Capacitor_SMD","CP_Elec_10x10.5"),("Capacitor_SMD","CP_Elec_10x12.5"),("Capacitor_SMD","CP_Elec_10x12.6")):
    f=pcbnew.FootprintLoad("/usr/share/kicad/footprints/"+lib+".pretty",n); print(n,[(p.GetNumber(),round(mm(p.GetPosition().x),2),round(mm(p.GetSize(pcbnew.F_Cu).x),2),round(mm(p.GetSize(pcbnew.F_Cu).y),2)) for p in f.Pads()] if f else None)
