import pathlib

VieCompy = {"version": 2.0, "git commit": 1, "SINEX version": 2.02}

# defines output color for warnings/ errors
ERROR_COLOR = ["\33[91m", "\33[0m"]
WARNING_COLOR = ["\33[93m", "\33[0m"]

# output
block_line = "=" * 147
arrow_line = [">" * 69, "<" * 70]

# TU Wien color concept
TU_color = {"blue": "#006699", "green": "#007E71", "yellow": "#E18922"}

# flags for fix/estimate/reduce
fix_est_red = {0: "fixed", 1: "estimated", 2: "reduced"}

# multiindex levels for pandas dataframes
MULTIINDEX_LEVELS = [
    "Technique",
    "Type",
    "Code",
    "Ref_Epoch",
    "Start_Epoch",
    "End_Epoch",
]

# potential blocks from SINEX file implemented in VieCompy
SINEX_BLOCK = [
    "FILE/REFERENCE",
    "FILE/COMMENT",
    "NUTATION/DATA",
    "PRECESSION/DATA",
    "SOURCE/ID",
    "SATELLITE/ID",
    "SITE/ID",
    "SITE/ECCENTRICITY",
    "SOLUTION/EPOCHS",
    "SOLUTION/STATISTICS",
    "SOLUTION/ESTIMATE",
    "SOLUTION/APRIORI",
    "SOLUTION/NORMAL_EQUATION_VECTOR",
    "SOLUTION/NORMAL_EQUATION_MATRIX L",
    "SOLUTION/NORMAL_CALIBRATION LOADING_EFFECT",
    "SOLUTION/MATRIX_ESTIMATE U COVA",
    "SOLUTION/MATRIX_APRIORI U INFO",
    "SOLUTION/MATRIX_APRIORI L INFO",
]

SINEX_REFERENCE_BLOCK = [
    "DESCRIPTION",
    "CONTACT",
    "SOFTWARE",
    "HARDWARE",
    "INPUT",
    "OUTPUT",
]

SINEX_STATISTICS_BLOCK = [
    "NUMBER OF OBSERVATIONS",
    "NUMBER OF UNKNOWNS",
    "NUMBER OF DEGREES OF FREEDOM",
    "SQUARE SUM OF RESIDUALS (VTPV)",
    "VARIANCE FACTOR",
    "WEIGHTED SQUARE SUM OF O-C",
]

SINEX_NEQ_storing = {
    "A": ["SOLUTION/MATRIX_APRIORI", "SOLUTION/MATRIX_ESTIMATE", "SOLUTION/STATISTICS"],
    "B": [
        "SOLUTION/MATRIX_APRIORI",
        "SOLUTION/NORMAL_EQUATION_MATRIX",
        "SOLUTION/NORMAL_EQUATION_VECTOR",
        "SOLUTION/STATISTICS",
    ],
    "C": [
        "SOLUTION/NORMAL_EQUATION_MATRIX",
        "SOLUTION/NORMAL_EQUATION_VECTOR",
        "SOLUTION/STATISTICS",
    ],
}

# default paths
OUT_PATH = pathlib.Path("viecompy/DATA/OUT")
TRF_PATH = pathlib.Path("viecompy/DATA/COMB/TRF")
CRF_PATH = pathlib.Path("viecompy/DATA/COMB/CRF")
EOP_PATH = pathlib.Path("viecompy/DATA/COMB/EOP")

# parameters and units implemented in VieCompy
KNOWN_TECHNIQUES = ["vlbi", "slr"]
KNOWN_PARAMETERS = {
    "TROTOT": "m",  # wet + dry tropospheric delay [m]
    "TGNTOT": "m",  # tropospheric gradient in north (wet + dry) [m]
    "TGETOT": "m",  # tropospheric gradient in east (wet + dry) [m]
    "XPO": "mas",  # X polar motion [mas]
    "YPO": "mas",  # Y polar motion [mas]
    "XPOR": ["mas/d", "ma/d"],  # X polar motion rate [mas/d]
    "YPOR": ["mas/d", "ma/d"],  # Y polar motion rate [mas/d]
    "UT": "ms",  # delta time UT1-UTC [ms]
    "LOD": "ms",  # length of day [ms]
    "NUT_X": "mas",  # nutation correction X [mas]
    "NUT_Y": "mas",  # nutation correction Y [mas]
    "NUTR_X": ["mas/d", "ma/d"],  # nutation rate X [mas/d]
    "NUTR_Y": ["mas/d", "ma/d"],  # nutation rate Y [mas/d]
    "RS_RA": "rad",  # radio source right ascension [rad]
    "RS_DE": "rad",  # radio source declination [rad]
    "RS_RAR": "rad/yr",  # radio source right ascension rate [rad/y]
    "RS_DER": "rad/yr",  # radio source declination rate [rad/y]
    "STAX": "m",  # station X coordinate [m]
    "STAY": "m",  # station Y coordinate [m]
    "STAZ": "m",  # station Z coordinate [m]
    "STAX_S": "m",  # station X coordinate (derived from satellite observations only) [m]
    "STAY_S": "m",  # station Y coordinate (derived from satellite observations only) [m]
    "STAZ_S": "m",  # station Z coordinate (derived from satellite observations only) [m]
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
    "ORBSMA": "m",  # orbit parameter (semi-major axis) [m]
    "ORBECC": "m",  # orbit parameter (eccentricity) [m]
    "ORBINC": "mas",  # orbit parameter (inclination) [mas]
    "ORBRAN": "mas",  # orbit parameter (right ascension of the ascending node) [mas]
    "ORBAOP": "mas",  # orbit parameter (argument of perigee) [mas]
    "ORBAOL": "mas",  # orbit parameter (argument of latitude) [mas]
    "ORB_D0": "nm/s2",  # orbit parameter (solar radiation pressure D0) [nm/s2]
    "ORB_Y0": "nm/s2",  # orbit parameter (solar radiation pressure Y0) [nm/s2]
    "ORB_B0": "nm/s2",  # orbit parameter (solar radiation pressure B0) [nm/s2]
    "ORB_DC": "nm/s2",  # orbit parameter (solar radiation pressure DC) [nm/s2]
    "ORB_YC": "nm/s2",  # orbit parameter (solar radiation pressure YC) [nm/s2]
    "ORB_BC": "nm/s2",  # orbit parameter (solar radiation pressure BC) [nm/s2]
    "ORB_DS": "nm/s2",  # orbit parameter (solar radiation pressure DS) [nm/s2]
    "ORB_YS": "nm/s2",  # orbit parameter (solar radiation pressure YS) [nm/s2]
    "ORB_BS": "nm/s2",  # orbit parameter (solar radiation pressure BS) [nm/s2]
}

EOP = ["XPO", "YPO", "UT", "NUT_X", "NUT_Y"]  # Earth Orientation Parameters
EOP_SINEX = [
    "XPO",
    "XPOR",
    "YPO",
    "YPOR",
    "UT",
    "LOD",
    "NUT_X",
    "NUTR_X",
    "NUT_Y",
    "NUTR_Y",
]  # Earth Orientation Parameters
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
ORB_OSC = [
    "ORBSMA",
    "ORBECC",
    "ORBINC",
    "ORBRAN",
    "ORBAOP",
    "ORBAOL",
]  # orbital parameter - osculating elements
ORB_DYN = [
    "ORB_D0",
    "ORB_Y0",
    "ORB_B0",
    "ORB_DC",
    "ORB_YC",
    "ORB_BC",
    "ORB_DS",
    "ORB_YS",
    "ORB_BS",
]  # orbital parameter - dynamic parameter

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
VELOCITY_TIES = {
    "inter": ["VELX_TIE_INTER", "VELY_TIE_INTER", "VELZ_TIE_INTER"],
    "intra": ["VELX_TIE_INTRA", "VELY_TIE_INTRA", "VELZ_TIE_INTRA"],
}

DAT = [
    "vlbi_datum_TRF_NNT",
    "vlbi_datum_TRF_NNR",
    "vlbi_datum_TRF_NNS",
    "vlbi_datum_CRF_NNR",
    "vlbi_datum_CRF_dz",
]

# constants
GM = 3.986004418 * 10**14  # gravity constant

# check if paths exist
check_param_path = [
    (
        [
            ["station_reduce_externalNTLcorrectionsATM"],
            ["station_reduce_externalNTLcorrectionsHYD"],
            ["station_reduce_externalNTLcorrectionsOCN"],
        ],
        ["path_station_ntlcorr"],
    ),
    (
        "local_ties",
        ["path_STA_localties"],
    ),
    (
        "vlbi",
        ["vlbi_path_in", "vlbi_path_station_codes", "vlbi_path_station_datum"],
    ),
    (
        "SOURADE",
        ["vlbi_path_source_datum"],
    ),
    (
        "station_reduce_selection",
        ["vlbi_path_station_reduce", "slr_path_station_reduce"],
    ),
    (
        "station_add_additionalbreaks",
        ["vlbi_path_station_additional_breaks", "slr_path_station_additional_breaks"],
    ),
    (
        "station_add_constant_velocity_constraints",
        ["vlbi_path_station_constant_velocity", "slr_path_station_velcons"],
    ),
    (
        "station_add_velocity_ties_constraints",
        ["vlbi_path_station_velocity_ties", "slr_path_station_velties"],
    ),
    (
        [["STAAR"], ["STAAE"], ["STAAN"]],
        ["vlbi_path_station_seasvar", "slr_path_station_seasvar"],
    ),
    (
        "source_reduce_selection",
        ["vlbi_path_source_reduce"],
    ),
    (
        "source_fix_selection",
        ["vlbi_path_source_fix"],
    ),
    ("slr", ["slr_path_in", "slr_path_station_codes", "slr_path_station_datum"]),
]


def _change_index_in_multiindex(
    index: tuple, type_in_multiindex: str, new_entry: object
) -> tuple:
    """This function is used to change the selected type in a MultiIndex.

    :param index: index of Multiindex Dataframe
    :type index: list of tuples or tuple
    :param type_in_multiindex: type of Multiindex Dataframe which should be replaced
    :type type_in_multiindex: str
    :param new_entry: new element
    :type new_entry: int/float/str

    :return: new index
    :rtype: tuple

    External calls:
    Generated by: Lisa Kern, 02-2023
    Updates:
    """

    position = MULTIINDEX_LEVELS.index(type_in_multiindex)
    index_list = list(index)
    index_list[position] = new_entry
    index_tuple = tuple(index_list)

    return index_tuple
