#######################################################################################################################
#                                             Parameterization of SINEX                                               #
#######################################################################################################################
# The following file contains information on how to configure SINEX files, which is not sufficiently provided in the
# file itself. In VIE solutions, the header is read and the information is extracted directly from it.
# parameter and currently implemented models:
#           TRF                  [itrf2014, itrf2020, itrf2020_u2023, dtrf2020, vievstrf(*)]
#           CRF                   ICRF, VieVS format and IVS_ScrNamesTable
#           EOP                  [C04]
#           tidal_UT_variations  [UT1R, UT1S]
#           ocean_tides          [IERS Desai Sibois, IERS Conventions 2003]
#           libration_UT         [IERS Conventions 2010]
#           libration_PM         [IERS Conventions 2010]
#
# (*) Attention! When selecting vievstrf, a hard-coded file version is used, check function read.read_a_priori_TRF!

target_parameterization = {
    "TRF": "itrf2020_u2024",
    "CRF": "",
    "EOP": "C04",
    "tidal_UT_variations": "UT1R",
    "ocean_tides": "IERS Desai Sibois",
    "libration_UT": "IERS Conventions 2010",
    "libration_PM": "IERS Conventions 2010",
}

########################################## analysis centers + parameter code ##########################################

esa2025b = {
    "TRF": "itrf2020_u2024",
    "CRF": "",
    "EOP": "C04",
    "tidal_UT_variations": "UT1R",
    "ocean_tides": "IERS Desai Sibois",
    "libration_UT": "IERS Conventions 2010",
    "libration_PM": "IERS Conventions 2010",
}
