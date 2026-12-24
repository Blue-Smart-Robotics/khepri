# -*- coding: utf-8 -*-
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Message import Message
try:
    for p in list(Message.DefaultMessenger_s().Printers()): Message.DefaultMessenger_s().RemovePrinter(p)
except Exception: pass
def step(s, f): w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); w.Write(f)
