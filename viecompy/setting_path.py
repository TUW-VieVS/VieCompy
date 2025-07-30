check_param_path = [
    (
        "VLBI_path_in",
        ParamGS["VLBI"],
        not os.path.exists(PathGS["VLBI_path_in"]),
        [PathGS["VLBI_path_in"]],
    ),
    (
        "SLR_path_in",
        ParamGS["SLR"],
        not os.path.exists(PathGS["SLR_path_in"]),
        [PathGS["SLR_path_in"]],
    ),
    (
        "VLBI_path_STA_datum",
        ParamGS["cons_datum_TRF_NNT"]
        or ParamGS["cons_datum_TRF_NNR"]
        or ParamGS["cons_datum_TRF_NNS"],
        not os.path.exists(PathGS["VLBI_path_STA_datum"]),
        [PathGS["VLBI_path_STA_datum"]],
    ),
    (
        "VLBI_path_STA_reduce",
        ParamGS["STA_reduce"],
        not os.path.exists(PathGS["VLBI_path_STA_reduce"]),
        [PathGS["VLBI_path_STA_reduce"]],
    ),
    (
        "VLBI_path_STA_additional_breaks",
        ParamGS["STA_additional_breaks"],
        not os.path.exists(PathGS["VLBI_path_STA_additional_breaks"]),
        [PathGS["VLBI_path_STA_additional_breaks"]],
    ),
    (
        "VLBI_path_STA_velcons",
        ParamGS["STA_velcons"],
        not os.path.exists(PathGS["VLBI_path_STA_velcons"]),
        [PathGS["VLBI_path_STA_velcons"]],
    ),
    (
        "VLBI_path_STA_velties",
        ParamGS["STA_velties"],
        not os.path.exists(PathGS["VLBI_path_STA_velties"]),
        [PathGS["VLBI_path_STA_velties"]],
    ),
    (
        "VLBI_path_STA_seasvar",
        ParamGS["STAAR"] or ParamGS["STAAE"] or ParamGS["STAAN"],
        not os.path.exists(PathGS["VLBI_path_STA_seasvar"]),
        [PathGS["VLBI_path_STA_seasvar"]],
    ),
    (
        "None",
        ParamGS["STA_reduceExternalNTLcorrections"],
        not os.path.exists(
            os.path.join(
                common.TRF_PATH,
                "NTSL/" + str(ParamGS["STA_reduceExternalNTLcorrections"]),
            )
        ),
        [
            os.path.join(
                common.TRF_PATH,
                "NTSL/" + str(ParamGS["STA_reduceExternalNTLcorrections"]),
            )
        ],
    ),
    (
        "None",
        ParamGS["STA_reduceExternalNTLcorrections"],
        not os.path.exists(
            os.path.join(
                common.TRF_PATH,
                "NTSL/"
                + str(ParamGS["STA_reduceExternalNTLcorrections"])
                + "/ntl_xyz.db",
            )
        ),
        [
            os.path.join(
                common.TRF_PATH,
                "NTSL/"
                + str(ParamGS["STA_reduceExternalNTLcorrections"])
                + "/ntl_xyz.db",
            )
        ],
    ),
    (
        "VLBI_path_SOU_datum",
        ParamGS["cons_datum_CRF_NNR"] or ParamGS["cons_datum_CRF_dz"],
        not os.path.exists(PathGS["VLBI_path_SOU_datum"]),
        [PathGS["VLBI_path_SOU_datum"]],
    ),
    (
        "VLBI_path_SOU_fix",
        ParamGS["SOU_fix"],
        not os.path.exists(PathGS["VLBI_path_SOU_fix"]),
        [PathGS["VLBI_path_SOU_fix"]],
    ),
    (
        "VLBI_path_SOU_reduce",
        ParamGS["SOU_reduce"],
        not os.path.exists(PathGS["VLBI_path_SOU_reduce"]),
        [PathGS["VLBI_path_SOU_reduce"]],
    ),
    (
        "SLR_path_STA_codes",
        ParamGS["SLR"],
        not os.path.exists(PathGS["SLR_path_STA_codes"]),
        [PathGS["SLR_path_STA_codes"]],
    ),
    (
        "SLR_path_STA_datum",
        ParamGS["cons_datum_TRF_NNT"]
        or ParamGS["cons_datum_TRF_NNR"]
        or ParamGS["cons_datum_TRF_NNS"],
        not os.path.exists(PathGS["SLR_path_STA_datum"]),
        [PathGS["SLR_path_STA_datum"]],
    ),
    (
        "SLR_path_STA_reduce",
        ParamGS["STA_reduce"],
        not os.path.exists(PathGS["SLR_path_STA_reduce"]),
        [PathGS["SLR_path_STA_reduce"]],
    ),
    (
        "SLR_path_STA_additional_breaks",
        ParamGS["STA_additional_breaks"],
        not os.path.exists(PathGS["SLR_path_STA_additional_breaks"]),
        [PathGS["SLR_path_STA_additional_breaks"]],
    ),
]
