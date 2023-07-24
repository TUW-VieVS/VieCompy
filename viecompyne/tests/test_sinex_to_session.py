from viecompyne.FUNCTIONS import SINEX2Session
from viecompyne.FUNCTIONS import read


PARAM_GS = {
    "PWCK": 2,
    "RQCK": 2,
    "BDCO": 2,
    "TROTOT": 2,
    "TGNTOT": 2,
    "TGETOT": 2,
    "STAX": 1,
    "STAY": 1,
    "STAZ": 1,
    "VELX": 0,
    "VELY": 0,
    "VELZ": 0,
    "RS_RA": 0,
    "RS_DE": 0,
    "AO": 0,
    "ACR": 0,
    "ACE": 0,
    "ACN": 0,
    "ASR": 0,
    "ASE": 0,
    "ASN": 0,
    "LPOLE": 0,
    "HPOLE": 0,
    "APLRG": 0,
    "XPO": 2,
    "YPO": 2,
    "UT": 2,
    "NUT_X": 2,
    "NUT_Y": 2,
    "TIDPM": 0,
    "TIDUT": 0,
    "cons_TROTOT_rel_cm": 1.5,
    "cons_TGETOT_rel_cm": 0.05,
    "cons_TGNTOT_rel_cm": 0.05,
    "cons_XPO_rel_mas": 10,
    "cons_YPO_rel_mas": 10,
    "cons_UT_rel_mas": 10,
    "cons_NUT_X_rel_mas": 0.0001,
    "cons_NUT_Y_rel_mas": 0.0001,
    "cons_datum_apply_min": 0,
    "cons_datum_TRF_method": "Helmert Rendering",
    "cons_datum_TRF_scaling_translation": "None",
    "cons_datum_TRF_scaling_rotation": "RE_const",
    "est_BWS": 1,
    "est_scale": 0,
    "est_dz": 1,
    "maxRMS": 2,
    "plot": 0,
    "reduce_stations": 1,
    "reduce_sources": 1,
    "LOVE": 0,
    "SHIDA": 0,
    "FCNset": 0,
    "accSSB": 0,
    "RS_VRA": 0,
    "RS_VDE": 0,
    "GAMMA": 0,
    "BDCO": 2,
}

PATH_GS = {
    "in": "viecompyne/tests/test_files/SINEX",
    "out": "CONT17XB",
    "sta_ao": "viecompyne/DATA/GLOB/TRF/AO/test_ao.txt",
    "sta_stseason": "viecompyne/DATA/GLOB/TRF/STSEASON/test_stseason.txt",
    "sta_aplrg": "viecompyne/DATA/GLOB/TRF/APLRG/test_aplrg.txt",
    "sta_datum": "viecompyne/DATA/GLOB/TRF/DATUM/TRF_datum_vie2020.txt",
    "sta_reduced": "viecompyne/DATA/GLOB/TRF/REDUCE/test_reduce.txt",
    "sta_fixed": "viecompyne/DATA/GLOB/TRF/FIXED/test_fix.txt",
    "sta_discont": "viecompyne/DATA/GLOB/TRF/DISCONT/VLBI-DISCONT.txt",
    "sta_velconst": "viecompyne/DATA/GLOB/TRF/VELOC/test_velconst.txt",
    "sta_velties": "viecompyne/DATA/GLOB/TRF/VELOC/TIES/test_velties.txt",
    "sou_datum": "viecompyne/DATA/GLOB/CRF/DATUM/test_datum.txt",
    "sou_fixed": "viecompyne/DATA/GLOB/CRF/FIXED/test_fixed.txt",
    "sou_reduced": "viecompyne/DATA/GLOB/CRF/REDUCE/test_reduced.txt",
    "ns_codes": "viecompyne/DATA/GLOB/TRF/ns-codes.txt",
}


def test_sinex_to_session():
    sinex_files = ["22FEB02XA_vie2023a.snx"]
    glob_info = read.readGSParameterization(PARAM_GS, PATH_GS)
    session = SINEX2Session.SINEX2Session(
        sinex_files, ParamGS=PARAM_GS, PathGS=PATH_GS, GLOB_info=glob_info
    )
    assert isinstance(session, dict)
