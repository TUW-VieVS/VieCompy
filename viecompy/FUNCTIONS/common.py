import pathlib

VieCompy = {"version": 1.0, "git commit": 1, "SINEX version": 2.02}

# defines output color for warnings/ errors
ERROR_COLOR = ["\33[91m", "\33[0m"]
WARNING_COLOR = ["\33[93m", "\33[0m"]

# flags for fix/estimate/reduce
fix_est_red = {0: "fixed", 1: "estimated", 2: "reduced"}

# multiindex levels for pandas dataframes
MULTIINDEX_LEVELS = ["Type", "Code", "Ref_Epoch", "Start_Epoch", "End_Epoch"]

# blocks from SINEX file implemented in VieCompy
BLOCK_NAMES = [
    "FILE/REFERENCE",
    "FILE/COMMENT",
    "NUTATION/DATA",
    "PRECESSION/DATA",
    "SOURCE/ID",
    "SITE/ID",
    "SITE/ECCENTRICITY",
    "SOLUTION/EPOCHS",
    "SOLUTION/STATISTICS",
    "SOLUTION/ESTIMATES",
    "SOLUTION/APRIORI",
    "SOLUTION/NORMAL_EQUATION_VECTOR",
    "SOLUTION/NORMAL_EQUATION_MATRIX L",
    "SOLUTION/NORMAL_CALIBRATION LOADING_EFFECT",
]

# default paths
OUT_PATH = pathlib.Path("viecompy/DATA/OUT")
TRF_PATH = pathlib.Path("viecompy/DATA/GLOB/TRF")
CRF_PATH = pathlib.Path("viecompy/DATA/GLOB/CRF")

# parameters and units implemented in VieCompy
KNOWN_PARAMETERS = {
    "TROTOT": "m",  # wet + dry tropospheric delay [m]
    "TGNTOT": "m",  # tropospheric gradient in north (wet + dry) [m]
    "TGETOT": "m",  # tropospheric gradient in east (wet + dry) [m]
    "XPO": "mas",  # X polar motion [mas]
    "YPO": "mas",  # Y polar motion [mas]
    "UT": "ms",  # delta time UT1-UTC [ms]
    "NUT_X": "mas",  # nutation correction X [mas]
    "NUT_Y": "mas",  # nutation correction Y [mas]
    "RS_RA": "rad",  # radio source right ascension [rad]
    "RS_DE": "rad",  # radio source declination [rad]
    "RS_RAR": "rad/yr",  # radio source right ascension rate [rad/y]
    "RS_DER": "rad/yr",  # radio source declination rate [rad/y]
    "STAX": "m",  # station X coordinate [m]
    "STAY": "m",  # station Y coordinate [m]
    "STAZ": "m",  # station Z coordinate [m]
    "VELX": "m/yr",  # station X velocity [m/yr]
    "VELY": "m/yr",  # station Y velocity [m/yr]
    "VELZ": "m/yr",  # station Z velocity [m/yr]
    "ARCsa": "m",  # seasonal harmonic amplitude (radial, cosine, semi-annual) [m]
    "AECsa": "m",  # seasonal harmonic amplitude (east, cosine, semi-annual) [m]
    "ANCsa": "m",  # seasonal harmonic amplitude (north, cosine, semi-annual) [m]
    "ARSsa": "m",  # seasonal harmonic amplitude (radial, sine, semi-annual) [m]
    "AESsa": "m",  # seasonal harmonic amplitude (east, sine, semi-annual) [m]
    "ANSsa": "m",  # seasonal harmonic amplitude (north, sine, semi-annual) [m]
    "ARCa": "m",  # seasonal harmonic amplitude (radial, cosine, annual) [m]
    "AECa": "m",  # seasonal harmonic amplitude (east, cosine, annual) [m]
    "ANCa": "m",  # seasonal harmonic amplitude (north, cosine, annual) [m]
    "ARSa": "m",  # seasonal harmonic amplitude (radial, sine, annual) [m]
    "AESa": "m",  # seasonal harmonic amplitude (east, sine, annual) [m]
    "ANSa": "m",  # seasonal harmonic amplitude (north, sine, annual) [m]
    "ORBSMA": "m",  # orbital parameter (semi major axis) [m]
    "ORBECC": "",  # orbital parameter (eccentricity) []
    "ORBINC": "mas",  # orbital parameter (inclination) [mas]
    "ORBRAN": "mas",  # orbital parameter (right ascension of ascending node) [mas]
    "ORBAOP": "mas",  # orbital parameter (argument of perigee) [mas]
    "ORBAOL": "mas",  # orbital parameter (argument of latitude) [mas]
}

EOP = ["XPO", "YPO", "UT", "NUT_X", "NUT_Y"]  # Earth Orientation Parameters
ATM = ["TROTOT", "TGETOT", "TGNTOT"]  # atmospheric parameter
SHA = [
    "ARCsa",
    "AECsa",
    "ANCsa",
    "ARSsa",
    "AESsa",
    "ANSsa",
    "ARCa",
    "AECa",
    "ANCa",
    "ARSa",
    "AESa",
    "ANSa",
]  # seasonal harmonic amplitudes
ORB = ["ORBSMA", "ORBECC", "ORBINC", "ORBRAN", "ORBAOP", "ORBAOL"]  # orbital parameter

# terrestrial transformation parameters
TRANSFORMATION_PARAMETERS_TRF = [
    "TRF_Tx",
    "TRF_Ty",
    "TRF_Tz",
    "TRF_m",
    "TRF_Rx",
    "TRF_Ry",
    "TRF_Rz",
    "TRF_Tx_rate",
    "TRF_Ty_rate",
    "TRF_Tz_rate",
    "TRF_m_rate",
    "TRF_Rx_rate",
    "TRF_Ry_rate",
    "TRF_Rz_rate",
]

# celestial transformation parameters
TRANSFORMATION_PARAMETERS_CRF = [
    "CRF_Rx",
    "CRF_Ry",
    "CRF_Rz",
    "CRF_Tz",
    "CRF_Rx_rate",
    "CRF_Ry_rate",
    "CRF_Rz_rate",
]

# velocity ties
VELOCITY_TIES = [
    "VTIE_X",
    "VTIE_Y",
    "VTIE_Z",
    "VCON_X",
    "VCON_Y",
    "VCON_Z",
]

DAT = [
    "cons_datum_TRF_NNT",
    "cons_datum_TRF_NNR",
    "cons_datum_TRF_NNS",
    "cons_datum_CRF_NNR",
    "cons_datum_CRF_dz",
]

# constants
GM = 3.986004418 * 10**14  # gravity constant
