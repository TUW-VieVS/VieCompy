#######################################################################################################################
#                                             Parameterization of SINEX                                               #
#######################################################################################################################
# The following file can be used to define additional information on models and parameterization used in input SINEX
# files, which is not sufficiently provided in the # file itself. In VIE solutions, the header is read and the
# information is extracted directly from it.
# Parameter and currently implemented models:
#           TRF                  [itrf2014, itrf2020, itrf2020_u2023, dtrf2020, vievstrf(*)]
#           CRF                  ICRF or VieVS formatted files and IVS_ScrNamesTable
#           EOP                  [C04_20_1962_now, ] (NA for information not available)
#           EOP_parameterization ["PWLO", "OR"] (piecewise linear offsets, offset+rate)
#           tidal_UT_variations  [UT1R, UT1S]
#           ocean_tides          [IERS Desai Sibois, IERS Conventions 2003]
#           libration_UT         [IERS Conventions 2010]
#           libration_PM         [IERS Conventions 2010]
#
# (*) Attention! When selecting vievstrf, a hard-coded file version is used, check function read.read_a_priori_TRF!
#
# Using the parameter "target", a priori transformations might be triggered if the parameter
# "perform_a_priori_transformations" in parameter.txt is activated.
# Implemented in VieCompy:
# - a priori transformation of a priori EOP values
# - a priori transformation of EOP parameterization (PWLO <-> OR)
# - epoch transformation

target = {
    "EOP": "C04_20_1962_now",
    "EOP_parameterization": "PWLO",
}

########################################## analysis centers + parameter code ##########################################
current = {
    "EOP": "C04_20_1962_now",
    "EOP_parameterization": "PWLO",
}
esa2025a = {
    "TRF": "itrf2020_u2024",
    "CRF": "icrf3sx",
    "EOP": "NA",
    "EOP_parameterization": "OR",
    "tidal_UT_variations": "UT1R",
    "ocean_tides": "IERS Desai Sibois",
    "libration_UT": "IERS Conventions 2010",
    "libration_PM": "IERS Conventions 2010",
}

esa2025b = {
    "TRF": "itrf2020_u2024",
    "CRF": "icrf3sx",
    "EOP": "NA",
    "EOP_parameterization": "OR",
    "tidal_UT_variations": "UT1R",
    "ocean_tides": "IERS Desai Sibois",
    "libration_UT": "IERS Conventions 2010",
    "libration_PM": "IERS Conventions 2010",
}
