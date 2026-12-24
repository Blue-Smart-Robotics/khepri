# rendu.py : rendu hors ecran (vtk). image(P, out, vue=(dir), haut, ...) ; P = liste de dict(T, c, a)
import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
def acteur(T, c, a=1.0, arete=None):
    n = len(T); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(T.reshape(-1, 3).astype(np.float32), deep=1))
    ca = vtk.vtkCellArray(); idx = np.empty((n, 4), np.int64); idx[:, 0] = 3; idx[:, 1:] = np.arange(3*n).reshape(-1, 3); ca.SetCells(n, numpy_to_vtkIdTypeArray(idx.ravel(), deep=1))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca); m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); ac = vtk.vtkActor(); ac.SetMapper(m); p = ac.GetProperty(); p.SetColor(*c); p.SetOpacity(a); p.SetInterpolationToFlat(); p.SetAmbient(.25); p.SetDiffuse(.75); p.SetSpecular(.1); L = [ac]
    if arete:
        cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.SetTolerance(1e-5); fe = vtk.vtkFeatureEdges(); fe.SetInputConnection(cl.GetOutputPort()); fe.SetFeatureAngle(25); fe.BoundaryEdgesOff(); fe.NonManifoldEdgesOff(); fe.ColoringOff(); m2 = vtk.vtkPolyDataMapper(); m2.SetInputConnection(fe.GetOutputPort()); m2.ScalarVisibilityOff(); a2 = vtk.vtkActor(); a2.SetMapper(m2); a2.GetProperty().SetColor(*[v*.35 for v in c]); a2.GetProperty().SetLineWidth(1.2); L.append(a2)
    return L
def image(P, out, vue=(1, -1, 1), haut=(0, 1, 0), w=1200, h=900, centre=None, taille=None, fond=(1, 1, 1), coupe=None, arete=True, para=True):
    R = vtk.vtkRenderer(); R.SetBackground(*fond)
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for p in P:
        T = p["T"]
        if len(T) == 0: continue
        lo = np.minimum(lo, T.reshape(-1, 3).min(0)); hi = np.maximum(hi, T.reshape(-1, 3).max(0))
        for a in acteur(T, p.get("c") or (.6, .6, .65), p.get("a", 1.0), arete):
            if coupe:
                for o, n in coupe: pl = vtk.vtkPlane(); pl.SetOrigin(*o); pl.SetNormal(*n); a.GetMapper().AddClippingPlane(pl)
            R.AddActor(a)
    W = vtk.vtkRenderWindow(); W.SetOffScreenRendering(1); W.SetSize(w, h); W.SetMultiSamples(4); W.AddRenderer(R)
    c = np.array(centre if centre is not None else (lo+hi)/2, float); d = np.array(vue, float); d /= np.linalg.norm(d); s = taille or np.linalg.norm(hi-lo)*0.55
    C = R.GetActiveCamera(); C.SetFocalPoint(*c); C.SetPosition(*(c+d*s*6)); C.SetViewUp(*haut)
    if para: C.ParallelProjectionOn(); C.SetParallelScale(s)
    R.ResetCameraClippingRange(); k = vtk.vtkLight(); k.SetLightTypeToCameraLight(); k.SetPosition(-.6, .8, 1); k.SetIntensity(.55); R.AddLight(k); W.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(W); g.ReadFrontBufferOff(); g.Update(); wr = vtk.vtkPNGWriter(); wr.SetFileName(out); wr.SetInputConnection(g.GetOutputPort()); wr.Write()
if __name__ == "__main__":
    import scene, sys
    P = [p for p in scene.parts() if "Cadre_Ventilateur" in p["nom"]]; image(P, "cadre1.png", (-.6, .5, 1)); image(P, "cadre2.png", (.6, .5, -1))
