import concurrent
import copy
import glob
import itertools
import logging.config
import math
import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
import pickle
import psutil
import re
import scipy as sc
import shutil
import sqlite3
import sys
import time
import traceback

from . import transform_basic
from . import transform_coord
from . import common
from .common import _change_index_in_multiindex
from . import check
from . import read

LOG = logging.getLogger(__name__)
CI = common.MULTIINDEX_LEVELS

terms_zonal_tide_full = np.array(
    [
        # l l' F  D Omega   Bi      Ci      Bi'     Ci'
        [1, 0, 2, 2, 2, -0.0235, 0.0000, 0.2617, 0.0000],
        [2, 0, 2, 0, 1, -0.0404, 0.0000, 0.3706, 0.0000],
        [2, 0, 2, 0, 2, -0.0987, 0.0000, 0.9041, 0.0000],
        [0, 0, 2, 2, 1, -0.0508, 0.0000, 0.4499, 0.0000],
        [0, 0, 2, 2, 2, -0.1231, 0.0000, 1.0904, 0.0000],
        [1, 0, 2, 0, 0, -0.0385, 0.0000, 0.2659, 0.0000],
        [1, 0, 2, 0, 1, -0.4108, 0.0000, 2.8298, 0.0000],
        [1, 0, 2, 0, 2, -0.9926, 0.0000, 6.8291, 0.0000],
        [3, 0, 0, 0, 0, -0.0179, 0.0000, 0.1222, 0.0000],
        [-1, 0, 2, 2, 1, -0.0818, 0.0000, 0.5384, 0.0000],
        [-1, 0, 2, 2, 2, -0.1974, 0.0000, 1.2978, 0.0000],
        [1, 0, 0, 2, 0, -0.0761, 0.0000, 0.4976, 0.0000],
        [2, 0, 2, -2, 2, 0.0216, 0.0000, -0.1060, 0.0000],
        [0, 1, 2, 0, 2, 0.0254, 0.0000, -0.1211, 0.0000],
        [0, 0, 2, 0, 0, -0.2989, 0.0000, 1.3804, 0.0000],
        [0, 0, 2, 0, 1, -3.1873, 0.2010, 14.6890, 0.9266],
        [0, 0, 2, 0, 2, -7.8468, 0.5320, 36.0910, 2.4469],
        [2, 0, 0, 0, -1, 0.0216, 0.0000, -0.0988, 0.0000],
        [2, 0, 0, 0, 0, -0.3384, 0.0000, 1.5433, 0.0000],
        [2, 0, 0, 0, 1, 0.0179, 0.0000, -0.0813, 0.0000],
        [0, -1, 2, 0, 2, -0.0244, 0.0000, 0.1082, 0.0000],
        [0, 0, 0, 2, -1, 0.0470, 0.0000, -0.2004, 0.0000],
        [0, 0, 0, 2, 0, -0.7341, 0.0000, 3.1240, 0.0000],
        [0, 0, 0, 2, 1, -0.0526, 0.0000, 0.2235, 0.0000],
        [0, -1, 0, 2, 0, -0.0508, 0.0000, 0.2073, 0.0000],
        [1, 0, 2, -2, 1, 0.0498, 0.0000, -0.1312, 0.0000],
        [1, 0, 2, -2, 2, 0.1006, 0.0000, -0.2640, 0.0000],
        [1, 1, 0, 0, 0, 0.0395, 0.0000, -0.0968, 0.0000],
        [-1, 0, 2, 0, 0, 0.0470, 0.0000, -0.1099, 0.0000],
        [-1, 0, 2, 0, 1, 0.1767, 0.0000, -0.4115, 0.0000],
        [-1, 0, 2, 0, 2, 0.4352, 0.0000, -1.0093, 0.0000],
        [1, 0, 0, 0, -1, 0.5339, 0.0000, -1.2224, 0.0000],
        [1, 0, 0, 0, 0, -8.4046, 0.2500, 19.1647, 0.5701],
        [1, 0, 0, 0, 1, 0.5443, 0.0000, -1.2360, 0.0000],
        [0, 0, 0, 1, 0, 0.0470, 0.0000, -0.1000, 0.0000],
        [1, -1, 0, 0, 0, -0.0555, 0.0000, 0.1169, 0.0000],
        [-1, 0, 0, 2, -1, 0.1175, 0.0000, -0.2332, 0.0000],
        [-1, 0, 0, 2, 0, -1.8236, 0.0000, 3.6018, 0.0000],
        [-1, 0, 0, 2, 1, 0.1316, 0.0000, -0.2587, 0.0000],
        [1, 0, -2, 2, -1, 0.0179, 0.0000, -0.0344, 0.0000],
        [-1, -1, 0, 2, 0, -0.0855, 0.0000, 0.1542, 0.0000],
        [0, 2, 2, -2, 2, -0.0573, 0.0000, 0.0395, 0.0000],
        [0, 1, 2, -2, 1, 0.0329, 0.0000, -0.0173, 0.0000],
        [0, 1, 2, -2, 2, -1.8847, 0.0000, 0.9726, 0.0000],
        [0, 0, 2, -2, 0, 0.2510, 0.0000, -0.0910, 0.0000],
        [0, 0, 2, -2, 1, 1.1703, 0.0000, -0.4135, 0.0000],
        [0, 0, 2, -2, 2, -49.7174, 0.4330, 17.1056, 0.1490],
        [0, 2, 0, 0, 0, -0.1936, 0.0000, 0.0666, 0.0000],
        [2, 0, 0, -2, -1, 0.0489, 0.0000, -0.0154, 0.0000],
        [2, 0, 0, -2, 0, -0.5471, 0.0000, 0.1670, 0.0000],
        [2, 0, 0, -2, 1, 0.0367, 0.0000, -0.0108, 0.0000],
        [0, -1, 2, -2, 1, -0.0451, 0.0000, 0.0082, 0.0000],
        [0, 1, 0, 0, -1, 0.0921, 0.0000, -0.0167, 0.0000],
        [0, -1, 2, -2, 2, 0.8281, 0.0000, -0.1425, 0.0000],
        [0, 1, 0, 0, 0, -15.8887, 0.1530, 2.7332, 0.0263],
        [0, 1, 0, 0, 1, -0.1382, 0.0000, 0.0225, 0.0000],
        [1, 0, 0, -1, 0, 0.0348, 0.0000, -0.0053, 0.0000],
        [2, 0, -2, 0, 0, -0.1372, 0.0000, -0.0079, 0.0000],
        [-2, 0, 2, 0, 1, 0.4211, 0.0000, -0.0203, 0.0000],
        [-1, 1, 0, 1, 0, -0.0404, 0.0000, 0.0008, 0.0000],
        [0, 0, 0, 0, 2, 7.8998, 0.0000, 0.1460, 0.0000],
        [0, 0, 0, 0, 1, -1617.2681, 0.0000, -14.9471, 0.0000],
    ],
    dtype=float,
)

eop_groups = {
    "XYPO": ["XPO", "YPO"],
    "UT": ["UT"],
    "NUTXY": ["NUT_X", "NUT_Y"],
}


class SINGLESESSION:
    """Class with information on single-session solution

    :param N: normal matrix (of reduced parameters, N22)
    :type N: MultiIndex DataFrame
    :param b: right hand side vector (of reduced parameters, b2)
    :type b: MultiIndex Series
    :param lTPl: weighted square sum of observed-computed (lTPl)
    :type lTPl: float
    :param vTPv: squared sum of residuals (vTPv)
    :type vTPv: float
    :param x0_ref: a priori vector
    :type x0_ref: MultiIndex Series
    :param mx0_ref: a priori standard deviation vector
    :type mx0_ref: MultiIndex Series


    Generated by: Lisa Kern, 10-2025
    """

    def __init__(
        self,
        N=None,
        b=None,
        lTPl=None,
        vTPv=None,
        x0=None,
    ):
        self.N = N
        self.b = b
        self.lTPl = lTPl
        self.vTPv = vTPv
        self.x0 = x0


class BACKWARD:
    """Class with information on backward solution

    :param N11: N11 matrix
    :type N11: MultiIndex DataFrame
    :param N12: N12 matrix
    :type N12: MultiIndex DataFrame
    :param invN22: N22 inverse matrix
    :type invN22: MultiIndex DataFrame
    :param b1: right hand side vector of estimated parameters
    :type b1: MultiIndex Series
    :param b2: right hand side vector of reduced parameters
    :type b2: MultiIndex Series
    :param lTPl: weighted square sum of observed-computed (lTPl)
    :type lTPl: float
    :param vTPv: squared sum of residuals (vTPv)
    :type vTPv: float
    :param x0: a priori vector
    :type x0: MultiIndex Series


    Generated by: Lisa Kern, 02-2023
    """

    def __init__(
        self,
        N11=None,
        N12=None,
        invN22=None,
        b1=None,
        b2=None,
        lTPl=None,
        vTPv=None,
        x0=None,
    ):
        self.N11 = N11  # N11 matrix
        self.N12 = N12  # N12 matrix
        self.invN22 = invN22  # inverse of N22 matrix
        self.b1 = b1  # right hand side vector of estimated parameters
        self.b2 = b2  # right hand side vector of reduced parameters
        self.lTPl = lTPl  # weighted square sum of observed-computed (lTPl)
        self.vTPv = vTPv  # squared sum of residuals (vTPv)
        self.x0 = x0


class BACKWARD_SINGLESESSION_Sol:
    """Class with information on estimates and covariance information of backward/single-session solution

    :param dx: estimates
    :type dx: MultiIndex Series
    :param x: estimates + a priori
    :type x: MultiIndex Series
    :param lTPl: weighted square sum of observed-computed (lTPl)
    :type lTPl: float
    :param vTPv: squared sum of residuals (vTPv)
    :type vTPv: float
    :param Q: covariance matrix
    :type Q: MultiIndex DataFrame

    Generated by: Lisa Kern, 06-2025
    """

    def __init__(
        self,
        dx,
        x,
        lTPl,
        vTPv,
        Q,
    ):
        self.dx = dx
        self.x = x
        self.lTPl = lTPl
        self.vTPv = vTPv
        self.Q = Q


def adjustSNXNEQinfo(currentNEQ, x, x0, statistics, currentMethod):
    """This function is used to adjust the NEQ information of SINEX files.

    :param currentNEQ: current NEQ information
    :type currentNEQ: dict
    :param x: estimates
    :type x: pandas Series
    :param x0: a priori values
    :type x0: pandas Series
    :param statistics: statistics block of sinex file
    :type statistics: dict
    :param currentMethod: NEQ storing method of current SINEX file
    :type currentMethod: str

    :return: updated NEQ information and statistics
    :rtype: dict, dict

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """
    if currentMethod == "DGF_A":
        adjustedNEQ, statistics = _adjust_snx_neq_dgf2C(currentNEQ, x, x0, statistics)
    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "\tadjustSNXNEQinfo: Method of storing NEQ not known, information can not be "
            "adjusted. Process stops ..." + common.ERROR_COLOR[1]
        )
        exit()
    return adjustedNEQ, statistics


def _adjust_snx_neq_dgf2C(currentNEQ, x, x0, statistics):
    """This function is used to adjust the NEQ information of SINEX files provided by DGF to method C.

    :param currentNEQ: current NEQ information
    :type currentNEQ: dict
    :param x: estimates
    :type x: pandas Series
    :param x0: a priori values
    :type x0: pandas Series
    :param statistics: statistics block of sinex file
    :type statistics: dict

    :return: updated NEQ information and statistics
    :rtype: dict, dict

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """
    # calculate normal equation matrix
    ## get Ntotal from covariance matrix
    Ktotal = currentNEQ["Kt"]  # covariance matrix
    s02 = statistics["VARIANCE_FACTOR"]
    Ntotal = pd.DataFrame(np.linalg.inv(Ktotal).dot(s02))

    ## remove constraints
    Nconstr = currentNEQ["Nc"]
    N = Ntotal - Nconstr

    # calculate normal equation vector
    ## calculate difference between estimates and a priori values
    dx = x["Estimated_value"].subtract(x0["Estimated_value"])
    b = N.dot(dx)

    b_df = x.iloc[:, :7]
    b_df = pd.concat([b_df, b], axis=1)
    b_df.columns.values[-1] = "Estimated_value"

    # calculate lTPl from vTPv - if not in SINEX
    if "WEIGHTED SQUARE SUM OF O-C" not in statistics:
        LOG.error(
            common.ERROR_COLOR[0]
            + "lTPl value is not provided in the SINEX file. Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()
    return {"N": N, "b": b_df}, statistics


def transform_EOP_parameterization(
    currentNEQ: dict,
    x0: pd.DataFrame,
    statistics: dict,
    parameterization: dict,
    flag_print2console: int,
):
    """This function is used to transform the a priori EOP parameterization information.

    :param currentNEQ: current NEQ information
    :type currentNEQ: dict
    :param x0: a priori block of sinex file
    :type x0: pd.DataFrame
    :param statistics: statistics of adjustment
    :type statistics: dict
    :param parameterization: "current"/"target" a priori parameterization/models/corrections
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: updated NEQ and apriori information
    :rtype: dict

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """
    if flag_print2console:
        LOG.info(" Starting EOP parameterization transformation!")

    N = currentNEQ["N"]
    b = currentNEQ["b"]

    potential_regularized_erp = ["UT", "LOD"]
    d = []

    ###################################################################################################################
    # The following steps are performed to transform the parameterization of EOP.
    # 1) Reduction: reverse tidal signal corrections UT/LOD (according to Petit and Luzum (2010))
    # 2) Transformation: PWLO <-> OR/O
    # 3) Reapplication: reapply tidal signal corrections at new epochs (according to Petit and Luzum (2010))
    ###################################################################################################################
    # get correction terms
    if (
        parameterization["target"]["EOP_parameterization"]
        != parameterization["current"]["EOP_parameterization"]
        and potential_regularized_erp
    ):
        if flag_print2console:
            LOG.info(
                " - EOP parameterization needs to be transformed! The following model corrections are reversed:"
            )
        ## get correction terms for old and new epochs and derive translation vector for transformation
        d = _get_tidalUTCorrections(
            b[b["Type"].isin(potential_regularized_erp)],
            parameterization,
            flag_print2console,
        )

    # transformation
    # A) OR -> PWLO
    if (
        parameterization["target"]["EOP_parameterization"] == "PWLO"
        and parameterization["current"]["EOP_parameterization"] == "OR"
    ):
        N, b, x0, statistics = _transform_OR2PWLO(
            N, b, x0, d, statistics, parameterization, flag_print2console
        )
        parameterization["current"]["EOP_parameterization"] = parameterization[
            "target"
        ]["EOP_parameterization"]
        parameterization["current"]["EOP_epochs"] = parameterization["target"][
            "EOP_epochs"
        ]

    # B) PWLO -> OR (only for writing SINEX file, VieCompy does only work with PWLO!)
    if (
        parameterization["target"]["EOP_parameterization"] == "OR"
        and parameterization["current"]["EOP_parameterization"] == "PWLO"
    ):
        LOG.warning(
            common.WARNING_COLOR[0]
            + "\ttransform_EOP_parameterization: EOP parameterization is transformed"
            " from PWLO to offset/rate for the generation of a new SINEX file. "
            "Process stops afterwards!" + common.WARNING_COLOR[1]
        )
        N, b, x0, statistics = _transform_PWLO2OR(
            N, b, x0, statistics, parameterization, flag_print2console
        )
        parameterization["current"]["EOP_parameterization"] = parameterization[
            "target"
        ]["EOP_parameterization"]
        parameterization["current"]["EOP_epochs"] = parameterization["target"][
            "EOP_epochs"
        ]

    ###################################################################################################################
    # 4) Transform a priori values
    ###################################################################################################################
    if parameterization["target"]["EOP"] != parameterization["current"]["EOP"]:
        if flag_print2console:
            LOG.info(" - EOP apriori values need to be transformed!")
        b, x0, statistics = transform_EOP_aprioriValues(
            N, b, x0, statistics, parameterization["target"]["EOP"], flag_print2console
        )
        parameterization["current"]["EOP"] = parameterization["target"]["EOP"]

    currentNEQ["N"] = N
    currentNEQ["b"] = b
    return currentNEQ, x0, statistics


def _get_rate_parameter(eop: str):
    """Get rate parameter belonging to EOP offset parameter."""
    if eop in ["XPO", "YPO"]:
        return eop + "R"
    if eop == "UT":
        return "LOD"
    if eop in ["NUT_X", "NUT_Y"]:
        return eop.replace("_", "R_", 1)
    return None


def _transform_OR2PWLO(
    N: pd.DataFrame,
    b: pd.DataFrame,
    x0: pd.DataFrame,
    di: pd.DataFrame,
    statistics: dict,
    parameterization: dict,
    flag_print2console: int,
):
    """This function is used to transform EOP from offset/rate parameterization to PWLO.

    :param N: normal matrix
    :type N: pd.DataFrame
    :param b: normal vector
    :type b: pd.DataFrame
    :param x0: a priori block
    :type x0: pd.DataFrame
    :param di: translation vector
    :type di: pd.DataFrame
    :param statistics: statistics of adjustment
    :type statistics: dict
    :param parameterization: "current"/"target" a priori parameterization/models/corrections
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: transformed NEQ information, a priori vector and statistics
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 05-2026
    Updates:
    """

    # check current and target parameterization
    eop_in_neq = sorted(set([t for t in b["Type"].values if t in common.EOP_SINEX]))
    curr_eop_param = {}
    check_eop_in_neq = set(eop_in_neq)

    pwlo_epochs = parameterization["target"]["EOP_epochs"]

    ## check parameterization and current epochs
    for eop_group, eop_parameters in eop_groups.items():
        eop_parameters_in_neq = [p for p in eop_parameters if p in eop_in_neq]
        if len(eop_parameters_in_neq) == 0:
            continue

        curr_eop_param[eop_group] = {"parameter": eop_parameters_in_neq}

        methods = []
        adjust_epochs = []

        for eop in eop_parameters_in_neq:
            find_eop = b[b["Type"] == eop].index.tolist()
            num_eop = len(find_eop)
            entries_refep = sorted(set(b.loc[find_eop]["Ref_Epoch"]))

            rate_parameter = _get_rate_parameter(eop)

            if rate_parameter in eop_in_neq:
                method = "offset + rate"
                adjust_epoch = "yes"
                check_eop_in_neq.remove(rate_parameter)
            else:
                method = "offset" if num_eop == 1 else "offsets"

                if entries_refep == pwlo_epochs or (
                    num_eop == 1 and entries_refep[0] in pwlo_epochs
                ):
                    adjust_epoch = "no"
                else:
                    adjust_epoch = "yes"

            methods.append(method)
            adjust_epochs.append(adjust_epoch)

            check_eop_in_neq.remove(eop)

        if len(set(methods)) > 1 or len(set(adjust_epochs)) > 1:
            LOG.error(
                common.ERROR_COLOR[0]
                + "\t_transform_OR2PWLO: Inconsistent EOP parameterization within "
                f"{eop_group}. Process stops ..." + common.ERROR_COLOR[1]
            )
            exit()

        curr_eop_param[eop_group]["method"] = methods[0]
        curr_eop_param[eop_group]["adjust_epoch"] = adjust_epochs[0]

    if len(check_eop_in_neq) > 0:
        LOG.error(
            common.ERROR_COLOR[0]
            + "\ttransform_EOP_parameterization: some of the EOP parameter in NEQ are not known. "
            "Please check the EOP parameter/parameterization! Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()
    del check_eop_in_neq, entries_refep, find_eop, eop, num_eop

    ###################################################################################################################
    # Perform linear parameter transformation (Parameter/Epoch transformation based on reduced values)
    if flag_print2console:
        LOG.info(" Performing transformation of EOP parameterization ...")

    ## Generate transformation matrix
    R = np.eye(len(N), len(N))  # linear transformation matrix
    ### A) parameter transformation (offset + rate to PWLO (at midnights before and after session))
    for eop in curr_eop_param.keys():
        if curr_eop_param[eop]["method"] == "offset + rate":
            for p in curr_eop_param[eop]["parameter"]:
                rate_parameter = _get_rate_parameter(p)

                ### polar motion
                if p in ["XPO", "YPO"]:
                    indices = (
                        b[b["Type"] == p].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )

                ### nutation offsets
                elif p in ["NUT_X", "NUT_Y"]:
                    indices = (
                        b[b["Type"] == p].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )
                ### UT - LOD
                elif p == "UT":
                    indices = (
                        b[b["Type"] == "UT"].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )
                else:
                    break

                #### form transformation matrix and adapt indices of dataframes
                Ri, new_index = _form_transformation_matrix_OR2PWLO(
                    indices, b, pwlo_epochs
                )
                R[np.ix_(indices, indices)] = R[np.ix_(indices, indices)] @ Ri
                b.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )
                x0.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )

    ### B) epoch transformation (offset(s) to PWLO at midnight)
    for eop in curr_eop_param.keys():
        if (
            curr_eop_param[eop]["method"] in ["offset", "offsets"]
            and curr_eop_param[eop]["adjust_epoch"] == "yes"
        ):
            for p in curr_eop_param[eop]["parameter"]:
                indices = b[b["Type"] == p].index.tolist()

                #### form transformation matrix and adapt indices of dataframes
                Ri, new_index = _form_transformation_matrix_O2PWLO(
                    indices, b, pwlo_epochs
                )
                R[np.ix_(indices, indices)] = R[np.ix_(indices, indices)] @ Ri
                b.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )
                x0.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )

    ## Generate transformation vectors
    t = np.zeros(
        len(N)
    )  # additive offset vector (forward - if new a priori values are introduced)
    d = x0.copy().assign(
        Estimated_value=0, Std_Dev=0
    )  # additive offset vector (inverse)
    if len(di) != 0:
        # ensure right sorting order of d vector
        keys = ["Type", "Ref_Epoch"]
        d, di = d.set_index(keys), di.set_index(keys)
        d.update(di[["Estimated_value"]])
        d = d.reset_index()

    ## Perform transformation on NEQ, x0 and statistics
    T = np.linalg.inv(R)
    Nt = N.dot(t)
    b_transformed = T.T.dot(b["Estimated_value"] - Nt)
    N_transformed = pd.DataFrame(T.T.dot(N).dot(T))
    statistics["WEIGHTED_SQUARE_SUM_OF_O-C"] = statistics[
        "WEIGHTED_SQUARE_SUM_OF_O-C"
    ] - t @ (2 * b["Estimated_value"] - Nt)
    x0["Estimated_value"] = R.dot(x0["Estimated_value"]) + d["Estimated_value"]
    b["Estimated_value"] = b_transformed

    return N_transformed, b, x0, statistics


def _transform_OR2PWLO_original(
    N: pd.DataFrame,
    b: pd.DataFrame,
    x0: pd.DataFrame,
    di: pd.DataFrame,
    statistics: dict,
    parameterization: dict,
    flag_print2console: int,
):
    """This function is used to transform EOP from offset/rate parameterization to PWLO.

    :param N: normal matrix
    :type N: pd.DataFrame
    :param b: normal vector
    :type b: pd.DataFrame
    :param x0: a priori block
    :type x0: pd.DataFrame
    :param di: translation vector
    :type di: pd.DataFrame
    :param statistics: statistics of adjustment
    :type statistics: dict
    :param parameterization: "current"/"target" a priori parameterization/models/corrections
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: transformed NEQ information, a priori vector and statistics
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 05-2026
    Updates:
    """

    # check current and target parameterization
    eop_in_neq = sorted(set([t for t in b["Type"].values if t in common.EOP_SINEX]))
    curr_eop_param = {}
    check_eop_in_neq = set(eop_in_neq)

    pwlo_epochs = parameterization["target"]["EOP_epochs"]

    ## check parameterization and current epochs
    for eop_group, eop_parameters in eop_groups.items():
        eop_parameters_in_neq = [p for p in eop_parameters if p in eop_in_neq]
        if len(eop_parameters_in_neq) == 0:
            continue

        curr_eop_param[eop_group] = {"parameter": eop_parameters_in_neq}

        methods = []
        adjust_epochs = []

        for eop in eop_parameters_in_neq:
            find_eop = b[b["Type"] == eop].index.tolist()
            num_eop = len(find_eop)
            entries_refep = sorted(set(b.loc[find_eop]["Ref_Epoch"]))

            rate_parameter = _get_rate_parameter(eop)

            if rate_parameter in eop_in_neq:
                method = "offset + rate"
                adjust_epoch = "yes"
                check_eop_in_neq.remove(rate_parameter)
            else:
                method = "offset" if num_eop == 1 else "offsets"

                if entries_refep == pwlo_epochs or (
                    num_eop == 1 and entries_refep[0] in pwlo_epochs
                ):
                    adjust_epoch = "no"
                else:
                    adjust_epoch = "yes"

            methods.append(method)
            adjust_epochs.append(adjust_epoch)

            check_eop_in_neq.remove(eop)

        if len(set(methods)) > 1 or len(set(adjust_epochs)) > 1:
            LOG.error(
                common.ERROR_COLOR[0]
                + "\t_transform_OR2PWLO: Inconsistent EOP parameterization within "
                f"{eop_group}. Process stops ..." + common.ERROR_COLOR[1]
            )
            exit()

        curr_eop_param[eop_group]["method"] = methods[0]
        curr_eop_param[eop_group]["adjust_epoch"] = adjust_epochs[0]

    if len(check_eop_in_neq) > 0:
        LOG.error(
            common.ERROR_COLOR[0]
            + "\ttransform_EOP_parameterization: some of the EOP parameter in NEQ are not known. "
            "Please check the EOP parameter/parameterization! Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()
    del check_eop_in_neq, entries_refep, find_eop, eop, num_eop

    ###################################################################################################################
    # Perform linear parameter transformation (Parameter/Epoch transformation based on reduced values)
    if flag_print2console:
        LOG.info(" Performing transformation of EOP parameterization ...")

    ## Generate transformation matrix
    R = np.eye(len(N), len(N))  # linear transformation matrix
    ### A) parameter transformation (offset + rate to PWLO (at midnights before and after session))
    for eop in curr_eop_param.keys():
        if curr_eop_param[eop]["method"] == "offset + rate":
            for p in curr_eop_param[eop]["parameter"]:
                rate_parameter = _get_rate_parameter(p)

                ### polar motion
                if p in ["XPO", "YPO"]:
                    indices = (
                        b[b["Type"] == p].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )

                ### nutation offsets
                elif p in ["NUT_X", "NUT_Y"]:
                    indices = (
                        b[b["Type"] == p].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )
                ### UT - LOD
                elif p == "UT":
                    indices = (
                        b[b["Type"] == "UT"].index.tolist()
                        + b[b["Type"] == rate_parameter].index.tolist()
                    )
                else:
                    break

                #### form transformation matrix and adapt indices of dataframes
                Ri, new_index = _form_transformation_matrix_OR2PWLO(
                    indices, b, pwlo_epochs
                )
                R[np.ix_(indices, indices)] = R[np.ix_(indices, indices)] @ Ri
                b.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )
                x0.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )

    ### B) epoch transformation (offset(s) to PWLO at midnight)
    for eop in curr_eop_param.keys():
        if (
            curr_eop_param[eop]["method"] in ["offset", "offsets"]
            and curr_eop_param[eop]["adjust_epoch"] == "yes"
        ):
            for p in curr_eop_param[eop]["parameter"]:
                indices = b[b["Type"] == p].index.tolist()

                #### form transformation matrix and adapt indices of dataframes
                Ri, new_index = _form_transformation_matrix_O2PWLO(
                    indices, b, pwlo_epochs
                )
                R[np.ix_(indices, indices)] = R[np.ix_(indices, indices)] @ Ri
                b.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )
                x0.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index, index=indices
                )

    ## Generate transformation vectors
    t = np.zeros(
        len(N)
    )  # additive offset vector (forward - if new a priori values are introduced)
    d = x0.copy().assign(
        Estimated_value=0, Std_Dev=0
    )  # additive offset vector (inverse)
    if len(di) != 0:
        # ensure right sorting order of d vector
        keys = ["Type", "Ref_Epoch"]
        d, di = d.set_index(keys), di.set_index(keys)
        d.update(di[["Estimated_value"]])
        d = d.reset_index()

    ## Perform transformation on NEQ, x0 and statistics
    T = np.linalg.inv(R)
    Nt = N.dot(t)
    b_transformed = T.T.dot(b["Estimated_value"] - Nt)
    N_transformed = pd.DataFrame(T.T.dot(N).dot(T))
    statistics["WEIGHTED_SQUARE_SUM_OF_O-C"] = statistics[
        "WEIGHTED_SQUARE_SUM_OF_O-C"
    ] - t @ (2 * b["Estimated_value"] - Nt)
    x0["Estimated_value"] = R.dot(x0["Estimated_value"]) + d["Estimated_value"]
    b["Estimated_value"] = b_transformed

    return N_transformed, b, x0, statistics


def _transform_PWLO2OR(
    N: pd.DataFrame,
    b: pd.DataFrame,
    x0: pd.DataFrame,
    statistics: dict,
    parameterization: dict,
    flag_print2console: int,
):
    """This function is used to transform EOP from PWLO parameterization to offset/rate parameterization.

    :param N: normal matrix
    :type N: pd.DataFrame
    :param b: normal vector
    :type b: pd.DataFrame
    :param x0: a priori block
    :type x0: pd.DataFrame
    :param statistics: statistics of adjustment
    :type statistics: dict
    :param parameterization: "current"/"target" a priori parameterization/models/corrections
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: transformed NEQ information, a priori vector and statistics
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 05-2026
    Updates:
    """

    # check current and target parameterization
    eop_in_neq = sorted(set([t for t in b["Type"].values if t in common.EOP_SINEX]))
    curr_eop_param = {}
    check_eop_in_neq = set(eop_in_neq)

    offset_parameters = common.EOP
    rate_parameters = [
        _get_rate_parameter(p)
        for p in offset_parameters
        if _get_rate_parameter(p) is not None
    ]

    ## check if current parameterization already contains rates
    rates_in_neq = [p for p in rate_parameters if p in eop_in_neq]

    if len(rates_in_neq) > 0:
        LOG.error(
            common.ERROR_COLOR[0]
            + "\t_transform_PWLO2OR: The current EOP parameterization seems to contain "
            f"rate parameters: {rates_in_neq}. Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()

    or_epoch = parameterization["target"]["EOP_epochs"]

    ## check parameterization and current epochs
    for eop_group, eop_parameters in eop_groups.items():
        eop_parameters_in_neq = [p for p in eop_parameters if p in eop_in_neq]
        if len(eop_parameters_in_neq) == 0:
            continue

        curr_eop_param[eop_group] = {"parameter": eop_parameters_in_neq}

        methods = []
        adjust_epochs = []

        for eop in eop_parameters_in_neq:
            find_eop = b[b["Type"] == eop].index.tolist()
            num_eop = len(find_eop)
            entries_refep = sorted(set(b.loc[find_eop]["Ref_Epoch"]))

            if len(entries_refep) == 2:
                method = "PWLO"
                adjust_epoch = "yes"
            elif len(entries_refep) == 1:
                method = "offset"
                if entries_refep[0] != or_epoch:
                    adjust_epoch = "yes"
                else:
                    adjust_epoch = "no"
            else:
                LOG.error(
                    common.ERROR_COLOR[0]
                    + "\t_transform_PWLO2OR: The current EOP parameterization seems to contain "
                    f"more than 2 PWLO for {eop}. The transformation of 3 offsets to one offset"
                    f" and rate has not been implemented yet. Process stops ..."
                    + common.ERROR_COLOR[1]
                )
                exit()

            methods.append(method)
            adjust_epochs.append(adjust_epoch)

            check_eop_in_neq.remove(eop)

        if len(set(methods)) > 1 or len(set(adjust_epochs)) > 1:
            LOG.error(
                common.ERROR_COLOR[0]
                + "\t_transform_OR2PWLO: Inconsistent EOP parameterization within "
                f"{eop_group}. Process stops ..." + common.ERROR_COLOR[1]
            )
            exit()

        curr_eop_param[eop_group]["method"] = methods[0]
        curr_eop_param[eop_group]["adjust_epoch"] = adjust_epochs[0]

    if len(check_eop_in_neq) > 0:
        LOG.error(
            common.ERROR_COLOR[0]
            + "\ttransform_EOP_parameterization: some of the EOP parameter in NEQ are not known. "
            "Please check the EOP parameter/parameterization! Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()
    del check_eop_in_neq, entries_refep, find_eop, eop, num_eop

    ###################################################################################################################
    # Perform linear parameter transformation (Parameter/Epoch transformation based on reduced values)
    if flag_print2console:
        LOG.info(" Performing linear parameter transformation ...")

    ## Generate transformation matrix
    R = np.eye(len(N), len(N))  # linear transformation matrix
    ### A) parameter transformation (PWLO to offset + rate at mid-session)
    for eop in curr_eop_param.keys():
        if curr_eop_param[eop]["method"] == "PWLO":
            for p in curr_eop_param[eop]["parameter"]:
                indices = b[b["Type"] == p].sort_values("Ref_Epoch").index.tolist()

                #### form transformation matrix and adapt indices of dataframes
                Ri, new_index = _form_transformation_matrix_PWLO2OR(
                    indices,
                    b,
                    or_epoch,
                )

                R[np.ix_(indices, indices)] = R[np.ix_(indices, indices)] @ Ri
                b.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index,
                    index=indices,
                )
                x0.loc[indices, new_index.keys()] = pd.DataFrame(
                    new_index,
                    index=indices,
                )

    ###################################################################################################################
    # Perform transformation on NEQ, x0 and statistics
    ###################################################################################################################
    N_index = N.index
    N_columns = N.columns

    N_array = N.to_numpy(dtype=float)
    b_estimated = b["Estimated_value"].to_numpy(dtype=float)
    x0_estimated = x0["Estimated_value"].to_numpy(dtype=float)

    T = np.linalg.inv(R)
    Nt = N_array.dot(t)

    b_transformed = T.T.dot(b_estimated - Nt)
    N_transformed = T.T.dot(N_array).dot(T)

    statistics["WEIGHTED_SQUARE_SUM_OF_O-C"] = statistics[
        "WEIGHTED_SQUARE_SUM_OF_O-C"
    ] - t @ (2 * b_estimated - Nt)

    x0["Estimated_value"] = R.dot(x0_estimated) + d
    b["Estimated_value"] = b_transformed
    N = pd.DataFrame(N_transformed, index=N_index, columns=N_columns)

    return N, b, x0, statistics


def _get_tidalERPCorrections(b_erp, parameterization, flag_print2console):
    """This function is used to collect all ERP corrections to account for long term tidal variations in the Earth
    rotation (UT/LOD) and high frequency variations for diurnal/subdiurnal ocean tides and the Earth's triaxiality
    (ERP) at the given epochs.

    :param b_erp: right-hand side vector of EOP entries
    :type b_erp: pd.DataFrame
    :param parameterization: a priori models/corrections applied to ERP/EOP which are transformed
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: array with corrections for EOP in NEQ system to be applied/reversed
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """

    # copy and make empty array for "collecting" corrections
    derp = copy.deepcopy(b_erp)
    derp = derp.reset_index(drop=True)
    derp["Estimated_value"] = np.zeros([len(b_erp), 1])

    # calculate Terrestrial Time of parameter epochs (correct for TAI-UTC)
    tai_utc = _calc_difference_TAI_UTC(derp["Ref_Epoch"].to_list())
    derp["Ref_Epoch_TT"] = derp["Ref_Epoch"] + (32.184 + tai_utc) / 86400
    derp["julian_centuries"] = (
        derp["Ref_Epoch_TT"] - 51544.5
    ) / 36525  # julian centuries since J2000.0

    # UT/LOD
    ## tidal variations (Defraigne and Smits)
    if tidal_UT_variations := parameterization.get("tidal_UT_variations"):
        derp = _calc_tidefreeER(derp, tidal_UT_variations)

    # ERP
    ## high frequency variations (diurnal/subdiurnal ocean tides and the Earth's triaxiality)
    if ocean_tides := parameterization.get("ocean_tides"):
        derp = _calc_highfreqERP_OceanTides(derp, ocean_tides, flag_print2console)
    if libration_PM := parameterization.get("libration_PM"):
        derp = _calc_highfreqERP_Libration(derp, "PM", libration_PM, flag_print2console)
    if libration_UT := parameterization.get("libration_UT"):
        derp = _calc_highfreqERP_Libration(derp, "UT", libration_UT, flag_print2console)

    return derp


def _get_tidalUTCorrections(b_erp, parameterization, flag_print2console):
    """This function is used to collect all ERP corrections to account for long term tidal variations in the Earth
    rotation (UT/LOD) and high frequency variations for diurnal/subdiurnal ocean tides and the Earth's triaxiality
    (ERP) at the given epochs.

    :param b_erp: right-hand side vector of EOP entries
    :type b_erp: pd.DataFrame
    :param parameterization: a priori models/corrections applied to ERP/EOP which are transformed
    :type parameterization: dict
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: array with translation vector for EOP transformation of NEQ system
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    # set up empty translation vector d
    d = copy.deepcopy(b_erp)
    d = d.reset_index(drop=True)
    d["Estimated_value"] = np.zeros([len(b_erp), 1])

    # set up empty correction vector
    epochs = (
        parameterization["current"]["EOP_epochs"]
        + parameterization["target"]["EOP_epochs"]
    )
    r = pd.concat(
        [b_erp.copy().assign(Ref_Epoch=epoch, Estimated_value=0) for epoch in epochs],
        ignore_index=True,
    )
    del r["Index"]

    # calculate Terrestrial Time of parameter epochs (correct for TAI-UTC)
    tai_utc = _calc_difference_TAI_UTC(r["Ref_Epoch"].to_list())
    r["Ref_Epoch_TT"] = r["Ref_Epoch"] + (32.184 + tai_utc) / 86400
    r["julian_centuries"] = (
        r["Ref_Epoch_TT"] - 51544.5
    ) / 36525  # julian centuries since J2000.0

    # UT/LOD
    ## tidal variations (Defraigne and Smits)
    if tidal_UT_variations := parameterization["current"].get("tidal_UT_variations"):
        if flag_print2console:
            LOG.info(f" - UT tidal variations: {tidal_UT_variations}")
        r_rdot = _calc_tidefreeER(
            r, tidal_UT_variations
        )  # corrections r and rates rdot

        if (
            parameterization["target"]["EOP_parameterization"] == "PWLO"
            and parameterization["current"]["EOP_parameterization"] == "OR"
        ):
            ti = parameterization["current"]["EOP_epochs"][0]

            # corrections r(t) = dut(t)
            r = r_rdot[r_rdot["Type"].eq("UT")].copy()

            # correction rate at ti rdot(ti) = dlod
            rdot_ti = r_rdot.loc[r_rdot["Type"].eq("LOD") & r_rdot["Ref_Epoch"].eq(ti)][
                "Estimated_value"
            ].iloc[0]

            # correction at ti and t1, t2, ... (tn)
            r_ti = r.loc[r["Ref_Epoch"].eq(ti)]["Estimated_value"].iloc[0]
            r_tn = r.loc[~r["Ref_Epoch"].eq(ti)].copy()

            # d(t) = r(tn) - r(ti) - (t - ti) * rdot(ti)
            d = r_tn.copy()
            d["Estimated_value"] = (
                r_tn["Estimated_value"] - r_ti - (r_tn["Ref_Epoch"] - ti) * rdot_ti
            )

    return d


def _calc_tidefreeER(r, model):
    """This function is used to calculate/get zonal Earth tides from Earth's rotational parameters (UT/LOD).
    Based on IERS Conventions 2010 (chapter 8) and RG_ZONT2 subroutine, part of the IERS Conventions software
    collection.

    :param r: empty array for corrections for UT/LOD
    :type r: pd.DataFrame
    :type r: str
    :param model: model for tidal UT variations ("UT1S_all" or "UT1R_<35d")
    :type model: str

    :return: array with corrections for UT/LOD
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    if model == "UT1S":  # all constituents
        terms_zonal_tide = terms_zonal_tide_full
    elif model == "UT1R":  # < 35d
        terms_zonal_tide = terms_zonal_tide_full[0:41]
    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "_calc_tidalERPCorrections: tidal UT variation setting not known, please"
            " select either UT1R or UT1S. Process stops ..." + common.ERROR_COLOR[1]
        )
        exit()

    mask_ut = r["Type"].eq("UT")
    mask_lod = r["Type"].eq("LOD")

    # UT
    ## calculate corrections at current epoch
    jc_ut = r.loc[mask_ut, "julian_centuries"]

    ### get fundamental arguments from IERS Conv. (only lunisolar arguments)
    FA_ut = _get_fundamental_arguments(jc_ut, "0")

    phi_ut = terms_zonal_tide[:, 0:5].dot(FA_ut)
    dut = (
        terms_zonal_tide[:, 5].reshape(1, -1).dot(np.sin(phi_ut))
        + terms_zonal_tide[:, 6].reshape(1, -1).dot(np.cos(phi_ut))
    ).ravel()
    dut = dut / 10.0  # 10^-4 s -> ms
    r.loc[mask_ut, "Estimated_value"] += dut

    # LOD
    ## calculate corrections at current epoch
    jc_lod = r.loc[mask_lod, "julian_centuries"]

    ### get fundamental arguments from IERS Conv. (only lunisolar arguments)
    FA_lod = _get_fundamental_arguments(jc_lod, "0")

    phi_lod = terms_zonal_tide[:, 0:5].dot(FA_lod)
    dlod = (
        terms_zonal_tide[:, 7].reshape(1, -1).dot(np.cos(phi_lod))
        + terms_zonal_tide[:, 8].reshape(1, -1).dot(np.sin(phi_lod))
    ).ravel()

    dlod = dlod / 100.0  # 10^-5 s -> ms
    r.loc[mask_lod, "Estimated_value"] += -dlod

    return r


def _calc_highfreqERP_OceanTides(derp, model, flag_print2console):
    """This function is used to calculate/get high frequency variations for diurnal/subdiurnal ocean tides on PM, UT
    and LOD.

    :param derp: array with corrections for ERP
    :type derp: pd.DataFrame
    :param model: model for ocean tides
    :type model: str
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: array with corrections for ERP
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    if flag_print2console:
        LOG.info(f" - high frequency ocean tides: {model}")
    # diurnal/subdiurnal tidal effects on PM, UT and LOD
    if model == "IERS Desai Sibois":
        # IERS Desai Sibois model (recommended by IERS 07/2019)
        # Delaunay arguments [0:5], GMST+pi coefficients of sin(arg) and cos(arg) for xp [muas], yp [muas], ut1 [mus], lod [mus]
        ## read file
        path = common.EOP_PATH / "eophf/IERS_Desai_Sibois.dat"

        ARG = np.genfromtxt(
            path,
            comments="%",
            delimiter=",",
            invalid_raise=False,
        )
    elif model == "IERS Conventions 2003":
        # IERS conventions 2003 (Table 8.2a+8.2b and 8.3a+8.3b)
        # Delaunay arguments [0:5], GMST+pi coefficients of sin(arg) and cos(arg) for xp [muas], yp [muas], ut1 [mus], lod [mus]
        ## read file
        path = common.EOP_PATH / "eophf/IERS_Conventions_2003.dat"

        ARG = np.genfromtxt(
            path,
            comments="%",
            delimiter=",",
            invalid_raise=False,
        )
    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "Model for high frequency variations in ERP caused by ocean tides is not known. Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()

    jc = derp["julian_centuries"]

    ## get fundamental arguments from IERS Conv. (lunisolar arguments + GMST+pi)
    FA = _get_fundamental_arguments(jc, "1")
    # DFA = _get_fundamental_arguments_dot(jc, "1")

    ## calculate corrections
    arg = ARG[:, 0:6].dot(FA)
    arg = arg % (2 * math.pi)
    # darg = ARG[:, 0:6].dot(DFA)

    xsin, xcos, ysin, ycos = ARG[:, 6], ARG[:, 7], ARG[:, 8], ARG[:, 9]
    utsin, utcos, lodsin, lodcos = ARG[:, 10], ARG[:, 11], ARG[:, 12], ARG[:, 13]

    for erp in ["UT", "LOD", "XPO", "YPO"]:
        tmp = derp[derp["Type"] == erp]
        if erp == "UT" and not tmp.empty:
            d = utcos.T.dot(np.cos(arg[:, tmp.index])) + utsin.T.dot(
                np.sin(arg[:, tmp.index])
            )
            d = d * 1e-3 if set(tmp["Unit"]) == {"ms"} else exit()  # mus to ms
        elif erp == "LOD" and not tmp.empty:
            d = lodcos.T.dot(np.cos(arg[:, tmp.index])) + lodsin.T.dot(
                np.sin(arg[:, tmp.index])
            )
            d = d * 1e-3 if set(tmp["Unit"]) == {"ms"} else exit()  # mus to ms
        elif erp == "XPO" and not tmp.empty:
            d = xcos.T.dot(np.cos(arg[:, tmp.index])) + xsin.T.dot(
                np.sin(arg[:, tmp.index])
            )
            d = d * 1e-3 if set(tmp["Unit"]) == {"mas"} else exit()  # muas to mas
        elif erp == "YPO" and not tmp.empty:
            d = ycos.T.dot(np.cos(arg[:, tmp.index])) + ysin.T.dot(
                np.sin(arg[:, tmp.index])
            )
            d = d * 1e-3 if set(tmp["Unit"]) == {"mas"} else exit()  # muas to mas

        if not tmp.empty:
            derp.loc[tmp.index, "Estimated_value"] += d

    return derp


def _calc_highfreqERP_Libration(derp, PMorUT, model, flag_print2console):
    """This function is used to calculate/get the effect of Earth's triaxiality (libration) on PM/UT.
    For the libration in PM 10 daily terms are accounted for and for UT/LOD 11 semi-diurnal terms.
    Based on IERS Conventions 2010, Table 5.1a (PM) and 5.1b (UT/LOD).

    :param derp: array with corrections for ERP
    :type derp: pd.DataFrame
    :param PMorUT: "PM" or "UT"
    :type PMorUT: str
    :param model: model for libration PM/UT
    :type model: str
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: array with corrections for ERP
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """

    if PMorUT == "PM":
        if model == "IERS Conventions 2010":  # (10 daily terms)
            if flag_print2console:
                LOG.info(f" - high frequency libration for PM: {model}")
            mask = derp["Type"].isin(["XPO", "YPO"])
            jc = derp.loc[mask, "julian_centuries"]

            ARG = np.array(
                [
                    [1, -1, 0, -2, 0, -1, -0.4, 0.3, -0.3, -0.4],
                    [1, -1, 0, -2, 0, -2, -2.3, 1.3, -1.3, -2.3],
                    [1, 1, 0, -2, -2, -2, -0.4, 0.3, -0.3, -0.4],
                    [1, 0, 0, -2, 0, -1, -2.1, 1.2, -1.2, -2.1],
                    [1, 0, 0, -2, 0, -2, -11.4, 6.5, -6.5, -11.4],
                    [1, -1, 0, 0, 0, 0, 0.8, -0.5, 0.5, 0.8],
                    [1, 0, 0, -2, 2, -2, -4.8, 2.7, -2.7, -4.8],
                    [1, 0, 0, 0, 0, 0, 14.3, -8.2, 8.2, 14.3],
                    [1, 0, 0, 0, 0, -1, 1.9, -1.1, 1.1, 1.9],
                    [1, 1, 0, 0, 0, 0, 0.8, -0.4, 0.4, 0.8],
                ]
            )

            ## get fundamental arguments from IERS Conv. (lunisolar arguments + GMST+pi)
            FA = _get_fundamental_arguments(jc, "1")

            ## calculate corrections
            arg = ARG[:, 0:6].dot(FA)
            arg = arg % (2 * math.pi)

            xsin, xcos = ARG[:, 6], ARG[:, 7]
            ysin, ycos = ARG[:, 8], ARG[:, 9]

            for i_ind, ind in enumerate(derp.loc[mask].index):
                if derp.loc[ind]["Type"] == "XPO":
                    d = np.cos(arg[:, i_ind]).T.dot(xcos) + np.sin(arg[:, i_ind]).T.dot(
                        xsin
                    )
                    d = (
                        d * 1e-3 if derp.loc[ind]["Unit"] == "mas" else exit()
                    )  # muas to mas
                elif derp.loc[ind]["Type"] == "YPO":
                    d = np.cos(arg[:, i_ind]).T.dot(ycos) + np.sin(arg[:, i_ind]).T.dot(
                        ysin
                    )
                    d = (
                        d * 1e-3 if derp.loc[ind]["Unit"] == "mas" else exit()
                    )  # muas to mas
                else:
                    exit()
                derp.loc[ind, "Estimated_value"] += d
        else:
            LOG.error(
                common.ERROR_COLOR[0]
                + "Model for high frequency variations in PM cause by libration is not known. Process stops ..."
                + common.ERROR_COLOR[1]
            )
            exit()

    elif PMorUT == "UT":
        if model == "IERS Conventions 2010":  # (11 semi-diurnal terms)
            if flag_print2console:
                LOG.info(f" - high frequency libration for UT: {model}")
            mask = derp["Type"].isin(["UT", "LOD"])
            jc = derp.loc[mask, "julian_centuries"]

            ARG = np.array(
                [
                    # gamma l l' F D Omega UT1_sin UT1_cos LOD_sin LOD_cos [mus]
                    [2, -2, 0, -2, 0, -2, 0.05, -0.03, -0.3, -0.6],
                    [2, 0, 0, -2, -2, -2, 0.06, -0.03, -0.4, -0.7],
                    [2, -1, 0, -2, 0, -2, 0.35, -0.20, -2.4, -4.2],
                    [2, 1, 0, -2, -2, -2, 0.07, -0.04, -0.5, -0.8],
                    [2, 0, 0, -2, 0, -1, -0.07, 0.04, 0.5, 0.8],
                    [2, 0, 0, -2, 0, -2, 1.75, -1.01, -12.2, -21.3],
                    [2, 1, 0, -2, 0, -2, -0.05, 0.03, 0.3, 0.6],
                    [2, 0, -1, -2, 2, -2, 0.05, -0.03, -0.3, -0.6],
                    [2, 0, 0, -2, 2, -2, 0.76, -0.44, -5.5, -9.5],
                    [2, 0, 0, 0, 0, 0, 0.21, -0.12, -1.5, -2.6],
                    [2, 0, 0, 0, 0, -1, 0.06, -0.04, -0.4, -0.8],
                ],
                dtype=float,
            )

            ## get fundamental arguments from IERS Conv. (lunisolar arguments + GMST+pi)
            FA = _get_fundamental_arguments(jc, "1")

            ## calculate corrections
            arg = ARG[:, 0:6].dot(FA)
            arg = arg % (2 * math.pi)

            utsin, utcos = ARG[:, 6], ARG[:, 7]
            lodsin, lodcos = ARG[:, 8], ARG[:, 9]

            for i_ind, ind in enumerate(derp.loc[mask].index):
                if derp.loc[ind]["Type"] == "UT":
                    d = np.cos(arg[:, i_ind]).T.dot(utcos) + np.sin(
                        arg[:, i_ind]
                    ).T.dot(utsin)
                    d = (
                        d * 1e-3 if derp.loc[ind]["Unit"] == "ms" else exit()
                    )  # mus to ms
                elif derp.loc[ind]["Type"] == "LOD":
                    d = np.cos(arg[:, i_ind]).T.dot(lodcos) + np.sin(
                        arg[:, i_ind]
                    ).T.dot(lodsin)
                    d = (
                        d * 1e-3 if derp.loc[ind]["Unit"] == "ms" else exit()
                    )  # mus to ms
                else:
                    exit()
                derp.loc[ind, "Estimated_value"] += d
        else:
            LOG.error(
                common.ERROR_COLOR[0]
                + "Model for high frequency variations in UT/LOD cause by libration is not known. Process stops ..."
                + common.ERROR_COLOR[1]
            )
            exit()
    return derp


def _get_fundamental_arguments(jc, mode):
    """This function is used to calculate/get the fundamental arguments of Lunisolar Nutation (FA[0:4]) and of
    Planetary Nutation (FA[5:13]).
    Based on IERS Conventions 2003 (Chapter 5).

    :param jc: julian centuries of Terrestrial Time since J2000
    :type jc: pd.Series
    :param mode: 0 (only Lunisolar arguments, [_x5]), 1 (+GMST+pi, [_x6]), 2 (all, [_x14])
    :type mode: str

    :return: fundamental arguments in rad
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    FA = np.zeros([14, len(jc)])
    jc2, jc3, jc4 = jc**2, jc**3, jc**4

    i = 0
    if mode == "0":
        n = 5
    elif mode == "1":
        n = 6
        ## GMST + pi
        FA[i] = (
            67310.54841
            + (876600 * 3600 + 8640184.812866) * jc
            + 0.093104 * jc2
            + -6.2e-6 * jc3
        ) * 15 + 648000
        i = 1
    else:
        n = 14

    ## mean anomaly of the Moon
    FA[i] = 485868.249036 + (
        1717915923.2178 * jc + (31.8792 * jc2 + (0.051635 * jc3 + -0.00024470 * jc4))
    )

    ## mean anomaly of the Sun
    FA[i + 1] = 1287104.793048 + (
        129596581.0481 * jc + (-0.5532 * jc2 + (0.000136 * jc3 + -0.00001149 * jc4))
    )

    ## mean longitude of the Moon minus mean longitude of the ascending node of the Moon
    FA[i + 2] = 335779.526232 + (
        1739527262.8478 * jc + (-12.7512 * jc2 + (-0.001037 * jc3 + 0.00000417 * jc4))
    )

    ## mean elongation of the Moon from the Sun
    FA[i + 3] = 1072260.703692 + (
        1602961601.2090 * jc + (-6.3706 * jc2 + (0.006593 * jc3 + -0.00003169 * jc4))
    )

    ## mean longitude of the ascending node of the Moon
    FA[i + 4] = 450160.398036 + (
        -6962890.5431 * jc + (7.4722 * jc2 + (0.007702 * jc3 + -0.00005939 * jc4))
    )

    FA = FA % 1296000
    FA_rad = FA * (math.pi / 180 / 3600)  # arcseconds to radians

    if mode == "2":
        FA_rad[i + 5] = 4.402608842 + 2608.7903141574 * jc
        FA_rad[i + 6] = 3.176146697 + 1021.3285546211 * jc
        FA_rad[i + 7] = 1.753470314 + 628.3075849991 * jc
        FA_rad[i + 8] = 6.203480913 + 334.0612426700 * jc
        FA_rad[i + 9] = 0.599546497 + 52.9690962641 * jc
        FA_rad[i + 10] = 0.874016757 + 21.3299104960 * jc
        FA_rad[i + 11] = 5.481293872 + 7.4781598567 * jc
        FA_rad[i + 12] = 5.311886287 + 3.8133035638 * jc
        FA_rad[i + 13] = 0.024381750 * jc + 0.00000538691 * jc2
    else:
        FA_rad = FA_rad[0:n, :]

    FA_rad = FA_rad % (2 * math.pi)
    return FA_rad


def _get_fundamental_arguments_dot(jc, mode):
    """This function is used to calculate/get the time-derivatives of the fundamental arguments of Lunisolar Nutation
    (FA[0:4]) and of Planetary Nutation (FA[5:13]).
    Based on IERS Conventions 2003 (chapter 5).

    :param jc: julian centuries of Terrestrial Time since J2000
    :type jc: pd.Series
    :param mode: 0 (only Lunisolar arguments, [_x5]), 1 (+GMST+pi, [_x6]), 2 (all, [_x14])
    :type mode: str

    :return: fundamental arguments in rad
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    dFA = np.zeros([14, len(jc)])
    jc2, jc3 = jc**2, jc**3

    i = 0
    if mode == "0":
        n = 5
    elif mode == "1":
        n = 6
        ## GMST + pi
        dFA[i] = (
            (876600 * 3600 + 8640184.812866) + 2 * 0.093104 * jc + 3 * (-6.2e-6) * jc2
        ) * 15
        i = 1
    else:
        n = 14

    ## mean anomaly of the Moon
    dFA[i] = 1717915923.2178 + (
        2 * 31.8792 * jc + (3 * 0.051635 * jc2 + 4 * (-0.00024470) * jc3)
    )

    ## mean anomaly of the Sun
    dFA[i + 1] = 129596581.0481 + (
        2 * (-0.5532) * jc + (3 * 0.000136 * jc2 + 4 * (-0.00001149) * jc3)
    )

    ## mean longitude of the Moon minus mean longitude of the ascending node of the Moon
    dFA[i + 2] = 1739527262.8478 + (
        2 * (-12.7512) * jc + (3 * (-0.001037) * jc2 + 4 * 0.00000417 * jc3)
    )

    ## mean elongation of the Moon from the Sun
    dFA[i + 3] = 1602961601.2090 + (
        2 * (-6.3706) * jc + (3 * 0.006593 * jc2 + 4 * (-0.00003169) * jc3)
    )

    ## mean longitude of the ascending node of the Moon
    dFA[i + 4] = -6962890.5431 + (
        2 * 7.4722 * jc + (3 * 0.007702 * jc2 + 4 * (-0.00005939) * jc3)
    )

    dFA_rad = dFA * (math.pi / 180 / 3600)  # arcseconds/century to radians/century

    if mode == "2":
        dFA_rad[i + 5] = 2608.7903141574
        dFA_rad[i + 6] = 1021.3285546211
        dFA_rad[i + 7] = 628.3075849991
        dFA_rad[i + 8] = 334.0612426700
        dFA_rad[i + 9] = 52.9690962641
        dFA_rad[i + 10] = 21.3299104960
        dFA_rad[i + 11] = 7.4781598567
        dFA_rad[i + 12] = 3.8133035638
        dFA_rad[i + 13] = 0.024381750 + 2 * 0.00000538691 * jc
    else:
        dFA_rad = dFA_rad[0:n, :]

    dFA_rad_per_day = dFA_rad / 36525.0
    return dFA_rad_per_day


def _applyTidalVariations(derp, b, N, lTPl, mode):
    """This function is used to reverse tidal variation corrections from ERPs priori to a parameter/epoch
    transformation.

    :param derp: correction vector
    :type derp: pd.DataFrame
    :param b: right-hand side vector
    :type b: pd.DataFrame
    :param N: normal matrix
    :type N: pd.DataFrame
    :param lTPl: lTPl value
    :type lTPl: float
    :param mode: "apply" or "reverse"
    :type mode: str

    :return: corrected right-hand side vector and lTPl value
    :rtype: pd.DataFrame, float

    External calls:
    Generated by: Lisa Kern, 02-2026
    Updates:
    """
    # set up correction vector
    dx = pd.Series(np.zeros(len(N)))
    dx[derp["Index"].to_numpy(dtype=int) - 1] = derp["Estimated_value"].to_numpy(
        dtype=float
    )
    Ndx = N.dot(dx)

    if mode == "reverse":
        # reverse corrections
        tmp = Ndx.subtract(2 * b["Estimated_value"])
        b["Estimated_value"] = b["Estimated_value"].subtract(Ndx)
        lTPl = lTPl + dx.dot(tmp)

    elif mode == "apply":
        # apply corrections
        tmp = Ndx + (2 * b["Estimated_value"]).to_numpy()
        b["Estimated_value"] = b["Estimated_value"].add(Ndx)
        lTPl = lTPl + dx.dot(tmp)

    return b, lTPl


def _calc_difference_TAI_UTC(epochs):
    leap_sec_max = "26:001:00000"
    leap_sec_max_mjd = transform_basic.yydoysssss2mjd(leap_sec_max)
    if any(np.array(epochs) > leap_sec_max_mjd):
        LOG.warning(
            common.WARNING_COLOR[0]
            + f"_calc_difference_TAI_UTC: Please check for leap seconds after "
            f"{leap_sec_max}!" + common.WARNING_COLOR[1]
        )

    leap_sec_epochs = np.array(
        [
            57754,
            57204,
            56109,
            54832,
            53736,
            51179,
            50630,
            50083,
            49534,
            49169,
            48804,
            48257,
            47892,
            47161,
            46247,
            45516,
            45151,
            44786,
            44239,
            43874,
            43509,
            43144,
            42778,
            42413,
            42048,
            41683,
            41499,
            41317,
        ]
    )

    dsec = np.array(
        [
            37,
            36,
            35,
            34,
            33,
            32,
            31,
            30,
            29,
            28,
            27,
            26,
            25,
            24,
            23,
            22,
            21,
            20,
            19,
            18,
            17,
            16,
            15,
            14,
            13,
            12,
            11,
            10,
        ]
    )

    tai_utc = np.zeros(len(epochs))
    for i_ep, ep in enumerate(epochs):
        mask = ep >= leap_sec_epochs
        if mask.any():
            tai_utc[i_ep] = dsec[mask][0]
    return tai_utc


def _form_transformation_matrix_O2PWLO(indices, b, pwlo_epochs):
    """This function is used to form the transformation matrix for a priori adjusting the parameterization of e.g. EOP
     from offset at a certain epoch t to midnight epoch ti.

    :param indices: indices of affected parameter in NEQ
    :type indices: list
    :param b: normal equation vector
    :type b: pd.Series
    :param pwlo_epochs: PWLO epochs
    :type pwlo_epochs: list

    :return: transformation matrix, new indices
    :rtype: np.array, pd.Series, list

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """

    R = np.zeros((len(indices), len(indices)))

    if len(indices) == 1:  # one offset - no transformation
        R[0] = 1
        return R, {}
    if len(indices) == 2:  # two offsets at not pwlo epochs/midnight
        t1c = b.loc[indices[0], "Ref_Epoch"]  # current epochs
        t2c = b.loc[indices[1], "Ref_Epoch"]
        t1n, t2n = pwlo_epochs[0], pwlo_epochs[1]  # new epochs

        R[0, 0] = 1 + (-t1n + t1c) / (t2c - t1c)
        R[0, 1] = (t1n - t1c) / (t2c - t1c)
        R[1, 0] = (-t2n + t2c) / (t2c - t1c)
        R[1, 1] = 1 + (t2n - t2c) / (t2c - t1c)

        new_indices = {"Ref_Epoch": [t1n, t2n]}
    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "form_transformation_matrix_O2PWLO: More than two estimates for EOP "
            "available. Process stops ..." + common.ERROR_COLOR[1]
        )
        exit()

    return R, new_indices


def _form_transformation_matrix_OR2PWLO(indices, b, pwlo_epochs):
    """This function is used to form the transformation matrix for a priori adjusting the parameterization of EOP
     from offset + rate to PWLO.

    :param indices: indices of affected parameter in NEQ
    :type indices: list
    :param b: normal equation vector
    :type b: pd.Series
    :param pwlo_epochs: PWLO epochs
    :type pwlo_epochs: list

    :return: transformation matrix, new indices
    :rtype: np.array, pd.Series

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """

    # offset + rate
    index_offset = indices[0]
    index_rate = indices[1]

    # current reference epoch and PWLO epochs
    tc = b.loc[index_offset, "Ref_Epoch"]

    if b.iloc[index_rate]["Type"] == "LOD":  # LOD = negative derivative
        sign = -1
    else:
        sign = 1

    R = np.array([[1, sign * (tn - tc)] for tn in pwlo_epochs])

    # adjust dataframe information
    new_indices = {
        "Ref_Epoch": pwlo_epochs,
        "Type": [b.loc[index_offset, "Type"]] * len(pwlo_epochs),
        "Unit": [b.loc[index_offset, "Unit"]] * len(pwlo_epochs),
    }

    return R, new_indices


def _form_transformation_matrix_PWLO2OR(indices, b, or_epoch):
    """This function is used to form the transformation matrix for a priori adjusting the parameterization of EOP
     from PWLO to offset + rate.

    :param indices: indices of affected parameter in NEQ
    :type indices: list
    :param b: normal equation vector
    :type b: pd.Series
    :param or_epoch: offset+rate epoch
    :type or_epoch: list

    :return: transformation matrix, new indices
    :rtype: np.array, pd.Series

    External calls:
    Generated by: Lisa Kern, 06-2026
    Updates:
    """

    # EOP
    index = indices[0]

    # current reference epochs and new OR epoch
    t1c = min(b.loc[indices, "Ref_Epoch"].values)
    t2c = max(b.loc[indices, "Ref_Epoch"].values)
    dtc = t2c - t1c
    tn = or_epoch[0]

    if b.iloc[index]["Type"] == "UT":  # LOD = negative derivative
        R = np.array([[(t2c - tn) / dtc, (tn - t1c) / dtc], [1 / dtc, -1 / dtc]])
    else:
        R = np.array([[(t2c - tn) / dtc, (tn - t1c) / dtc], [-1 / dtc, 1 / dtc]])

    # adjust dataframe information
    rate_parameter = _get_rate_parameter(b.loc[index, "Type"])
    new_indices = {
        "Ref_Epoch": [tn, tn],
        "Type": [b.loc[index, "Type"], rate_parameter],
        "Unit": [b.loc[index, "Unit"], common.KNOWN_PARAMETERS[rate_parameter]],
    }

    return R, new_indices


def _form_transformation_matrix_LOD2UT(indices, b):
    """This function is used to form the transformation matrix for a priori adjusting the parameterization of LOD to UT
    values via numerical integration.

    :param indices: indices of affected parameter in NEQ
    :type indices: list
    :param b: normal equation vector
    :type b: pd.Series

    :return: transformation matrix, updated normal equation vector
    :rtype: np.array, pd.Series

    External calls:
    Generated by: Lisa Kern, 07-2025
    Updates:
    """

    # LOD interval
    dt = []
    for i in range(len(indices) - 1):
        dt.append(b.iloc[indices[i + 1]]["Ref_Epoch"] - b.iloc[indices[i]]["Ref_Epoch"])
    dt = abs(dt[0])
    dt_s = dt * 86400  # s

    # get start UT_0 value (https://hpiers.obspm.fr/eop-pc/index.php?index=C04&lang=en)
    eop_file = os.path.join(
        common.EOP_PATH, "eopc04.12h.1984-now.txt"
    )  # C04 ITRF2020 sampled at 12h
    with open(eop_file, "r") as file:
        eop = file.readlines()
    eop = [t for t in eop if not t.startswith("#")]

    LOD_0 = transform_basic.mjd2datetime(b.loc[indices[0], "Ref_Epoch"])
    UT_0 = [
        t.split()[7]
        for t in eop
        if t.split()[0] == str(LOD_0.year)
        and t.split()[1] == str(LOD_0.month)
        and t.split()[2] == str(LOD_0.day)
    ]
    UT_0 = float(UT_0[0])  # s

    # transformation matrix = lower triangular matrix
    C = -(dt_s / 86400) * np.tril(np.ones((len(indices), len(indices))))

    # transformation vector
    c = UT_0 + np.array(range(len(indices))) * dt_s

    for i in range(len(indices)):
        # adjust dataframe information
        b.loc[indices[i], "Type"] = "UT"  # replace reference epoch
    return C, c, b


def transform_EOP_aprioriValues(
    N: pd.DataFrame,
    b: pd.DataFrame,
    x0: pd.DataFrame,
    statistics: dict,
    target_x0series: str,
    flag_print2console: int,
):
    """This function is used to transform between different a priori sets of EOP values.

    :param N: normal matrix
    :type N: pd.DataFrame
    :param b: normal vector
    :type b: pd.DataFrame
    :param x0: a priori block
    :type x0: pd.DataFrame
    :param statistics: statistics of adjustment
    :type statistics: dict
    :param target_x0series: name of target a priori EOP series
    :type target_x0series: str
    :param flag_print2console: flag for printing information to console
    :type flag_print2console: bool

    :return: transformed NEQ information, a priori vector and statistics
    :rtype: pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 05-2026
    Updates:
    """
    # get epochs
    eop_in_neq = x0[x0["Type"].isin(common.EOP)]
    eop_epochs = sorted(set(eop_in_neq["Ref_Epoch"]))

    # load target EOP values
    if target_x0series == "C04_20_1962_now":
        cols = [
            "YR",
            "MM",
            "DD",
            "HH",
            "MJD",
            "XPO",
            "YPO",
            "UT",
            "NUT_X",
            "NUT_Y",
            "XPOR",
            "YPOR",
            "LOD",
            "XPO_Er",
            "YPO_Er",
            "UT_Er",
            "NUT_X_Er",
            "NUT_Y_Er",
            "XPOR_Er",
            "YPOR_Er",
            "LOD_Er",
        ]
        path = os.path.join(common.EOP_PATH, "apriori/" + target_x0series + ".txt")
        x0_series = pd.read_csv(path, comment="#", sep=r"\s+", names=cols)
        x0_series = x0_series.set_index("MJD")

        ## extract values which could be relevant for interpolation
        x0_series = x0_series.loc[
            range(int(min(eop_epochs) - 5), int(max(eop_epochs) + 5))
        ]

        rows = []

        for idx, row in eop_in_neq.iterrows():
            typ = row["Type"]
            mjd = row["Ref_Epoch"]

            if not mjd.is_integer():
                num_epochs_interpolation = 4  # before and after
                epochs_interpolation = list(
                    range(
                        math.floor(mjd) - num_epochs_interpolation + 1,
                        math.floor(mjd) + 1,
                    )
                ) + list(
                    range(math.ceil(mjd), math.ceil(mjd) + num_epochs_interpolation)
                )
                values_interpolation = x0_series.loc[epochs_interpolation, typ]

                lagrange_interpolation = sc.interpolate.CubicSpline(
                    values_interpolation.index, values_interpolation.values
                )
                new_value = lagrange_interpolation(mjd) * 1000.0

                # lagrange_interpolation = np.polyfit(values_interpolation.index - math.floor(mjd), values_interpolation.values, len(values_interpolation) - 1)
                # lagrange_interpolation = np.poly1d(lagrange_interpolation)
                # new_value = lagrange_interpolation(mjd - math.floor(mjd)) * 1000.0
            else:
                new_value = x0_series.loc[mjd, typ] * 1000.0

            rows.append(
                {
                    "Index": row["Index"],
                    "Type": typ,
                    "Ref_Epoch": mjd,
                    "Estimated_value": new_value,
                }
            )

        x0_new = pd.DataFrame(rows)

    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "transform_EOP_aprioriSeries: not implemented yet! Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()

    # replace old a priori values in x0 with new ones
    x0_updated = x0.copy()
    x0_updated.loc[eop_in_neq.index, "Estimated_value"] = x0_new[
        "Estimated_value"
    ].to_numpy()

    # calculate translation vector t
    t = x0_updated["Estimated_value"].to_numpy() - x0["Estimated_value"].to_numpy()

    ###################################################################################################################
    # Perform parameter transformation
    if flag_print2console:
        LOG.info(" Performing transformation of EOP a priori values ...")

    ## Perform transformation on NEQ, x0 and statistics
    Nt = N.dot(t)
    b_transformed = b["Estimated_value"] - Nt
    statistics["WEIGHTED_SQUARE_SUM_OF_O-C"] = statistics[
        "WEIGHTED_SQUARE_SUM_OF_O-C"
    ] - t @ (2 * b["Estimated_value"] - Nt)
    b["Estimated_value"] = b_transformed

    return b, x0_updated, statistics


def adapt_x0(x0, code2name, vties, reference_epochs):
    """This function is used to adapt the a priori values.

    :param x0: collection of a priori values and uncertainties
    :type x0: dict
    :param code2name: conversion dictionary
    :type code2name: dict
    :param vties: information on velocity ties (within intervals of station/ between stations)
    :type vties: list
    :param reference_epochs: reference epochs of apriori TRF and final TRF
    :type reference_epochs: list

    :return: x0, mx0
    :rtype: pd.Series

    External calls:
    Generated by: Lisa Kern, 11-2023
    Updates:
    """

    mx0 = x0["mx0"]
    x0 = x0["x0"]
    current_refepoch = reference_epochs[0]
    final_refepoch = reference_epochs[1]

    # save coordinates of a priori TRF
    maskSTA = (
        x0.index.get_level_values("Type").isin(
            ["STAX", "STAY", "STAZ", "VELX", "VELY", "VELZ"]
        )
    ) & (x0.index.get_level_values("Ref_Epoch") == current_refepoch)
    ############################################################################################# check reference epoch
    if current_refepoch != final_refepoch:
        delta_refepoch = (final_refepoch - current_refepoch) / 365.25

        # transform coordinates
        x0_VELXYZ = x0[
            (x0.index.get_level_values("Type").isin(["VELX", "VELY", "VELZ"]))
            & (x0.index.get_level_values("Ref_Epoch") == current_refepoch)
        ]

        S = delta_refepoch * x0_VELXYZ
        S, _ = _adjust_multiindex_in_matrix(
            S,
            "Type",
            ["VELX", "VELY", "VELZ"],
            ["STAX", "STAY", "STAZ"],
            np.full(len(S.index), True, dtype=bool),
        )
        S = S.reindex(x0.index).fillna(0)
        x0 = x0 + S

        x0, _ = _adjust_multiindex_in_matrix(
            x0, "Ref_Epoch", [current_refepoch], [final_refepoch], maskSTA
        )
        mx0, _ = _adjust_multiindex_in_matrix(
            mx0, "Ref_Epoch", [current_refepoch], [final_refepoch], maskSTA
        )

    ########################################################################################### check for velocity ties
    # adapt x0
    observation_intervals = vties[2]
    name2code = {v: k for k, v in code2name.items()}
    observation_intervals_code = {
        name2code[key]: observation_intervals[key]
        for key in observation_intervals
        if key in name2code
    }
    ## check for velocity ties
    ### constant velocity
    constant_velocities = vties[0]
    for vtie in constant_velocities:
        code = [
            key for key, value in code2name.items() if value == vtie or vtie in value
        ][0]
        periods_of_constant_velocities = constant_velocities[vtie]

        master_x0 = x0[x0.index.get_level_values("Code") == code]

        for (
            period_of_constant_velocities
        ) in (
            periods_of_constant_velocities
        ):  # there could be more than one period of intervals of constant velocities
            for i_interval, interval in enumerate(period_of_constant_velocities):
                if i_interval == 0:
                    # get master velocity (first available interval) ...
                    master_x0_first_interval = master_x0[
                        master_x0.index.get_level_values("Start_Epoch") == interval[0]
                    ]
                else:  # ... and replace with velocities from other epochs
                    x0.loc[(slice(None), "VELX", code, slice(None), interval[0])] = (
                        master_x0_first_interval.xs("VELX", level="Type").values
                    )
                    x0.loc[(slice(None), "VELY", code, slice(None), interval[0])] = (
                        master_x0_first_interval.xs("VELY", level="Type").values
                    )
                    x0.loc[(slice(None), "VELZ", code, slice(None), interval[0])] = (
                        master_x0_first_interval.xs("VELZ", level="Type").values
                    )

        del vtie, code, master_x0

    # velocity ties
    velocity_ties = copy.deepcopy(vties[1])
    for veltie in velocity_ties:
        slaves = [t[1] for t in veltie[1]]
        count_occ_slaves = [slaves.count(t[1]) for t in veltie[1]]
        check_occ_slaves = [True if t > 1 else False for t in count_occ_slaves]
        affected_slaves = [t for i, t in enumerate(veltie[1]) if check_occ_slaves[i]]

        if len(affected_slaves) != 0:
            flag_int_most_common = check._find_most_common_interval(
                affected_slaves[0][1],
                [t[0] for t in affected_slaves],
                observation_intervals_code,
            )
            remove_veltie = affected_slaves[~flag_int_most_common]
            veltie[1].remove(remove_veltie)

        for vtie in veltie[1]:
            ## first entry is "master station", second is "slave"
            master_vtie = [
                _change_index_in_multiindex(vtie[0], "Type", t)
                for t in ["VELX", "VELY", "VELZ"]
            ]
            slave_vtie = [
                _change_index_in_multiindex(vtie[1], "Type", t)
                for t in ["VELX", "VELY", "VELZ"]
            ]

            x0.loc[slave_vtie] = x0.loc[master_vtie].values
            mx0.loc[slave_vtie] = mx0.loc[master_vtie].values

    return x0, mx0


def adapt_NEQx0_vlbi2satellite(estimation_type, x0_current, mx0_current, PathCS):
    """This function is used to adapt the NEQ system and a priori values, if VLBI observations to satellites are
    included in the system. If estimates should be derived separately, additional a priori values for station-related
    unknowns are introduced, i.e., values are copied. The NEQ system is not adjusted. Else if estimates are derived
    jointly from VLBI observations to quasar and satellite, entries of the NEQ system are combined and no additional x0
    are introduced.

    :param estimation_type: separate or combined
    :type estimation_type: string
    :param x0_current: a priori values
    :type x0_current: pd.Series
    :param mx0_current: a priori uncertainties
    :type mx0_current: pd.Series
    :param PathCS: paths of combined solution
    :type PathCS: dictionary

    :return: x0, mx0
    :rtype: pd.Series

    External calls:
    Generated by: Lisa Kern, 10-2025
    Updates:
    """
    # estimates are derived separately for VLBI observations to quasar and satellite
    if estimation_type == "separate":
        x0_add = x0_current[
            x0_current.index.get_level_values("Type").isin(
                ["STAX", "STAY", "STAZ", "VELX", "VELY", "VELZ"]
            )
        ]
        x0_add = x0_add.rename(
            index=lambda s: re.sub("vlbi", "vlbi2satellite", s), level="Technique"
        )
        x0_adapted = pd.concat([x0_current, x0_add], axis=0)

        mx0_add = mx0_current[
            mx0_current.index.get_level_values("Type").isin(
                ["STAX", "STAY", "STAZ", "VELX", "VELY", "VELZ"]
            )
        ]
        mx0_add = mx0_add.rename(
            index=lambda s: re.sub("vlbi", "vlbi2satellite", s), level="Technique"
        )
        mx0_adapted = pd.concat([mx0_current, mx0_add], axis=0)

    # estimates are derived jointly from VLBI observations to quasar and satellite
    elif estimation_type == "combined":
        x0_adapted = x0_current
        mx0_adapted = mx0_current

        path = common.OUT_PATH / PathCS["path_out"] / "CACHE"
        sessions = os.listdir(path)

        with concurrent.futures.ProcessPoolExecutor() as executor:
            executor.map(
                _combineNEQ_vlbi_qs,
                [x for x in sessions],
                itertools.repeat(PathCS["path_out"]),
            )
    else:
        LOG.error(
            common.ERROR_COLOR[0]
            + "Estimation type for VLBI observations to satellites not known! Process stops ..."
            + common.ERROR_COLOR[1]
        )
        exit()
    return x0_adapted, mx0_adapted


def _combineNEQ_vlbi_qs(
    sess,
    out_path,
):
    """This function is used to combine the NEQ system from VLBI observations to quasar and satellite to allow a
    joint estimation.

    :param sess: session name
    :type sess: string
    :param out_path: path to cache
    :type out_path: string

    External calls:
    Generated by: Lisa Kern, 10-2025
    Updates:
    """

    # read session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "rb") as file:
        csess = pickle.load(file)

    # combine entries in NEQ
    N = csess.N
    b = csess.b
    b = b.loc[N.index]  # make sure they have the same sorting order

    ## generate filtering masks
    mask_xyz = N.index.get_level_values("Type").isin(["STAX", "STAY", "STAZ"])
    mask_v = N.index.get_level_values("Technique") == "vlbi"
    mask_q = mask_xyz & mask_v
    mask_v2s = N.index.get_level_values("Technique") == "vlbi2satellite"
    mask_s = mask_xyz & mask_v2s

    ## perform parameter transformation for N and b (lTPl is invariant due to t = 0)
    ## with N = [TtNT TtNS; StNT StNS] and b = [Ttb, Stb], with T^T = [I I 0] and S^T = [0 0 I]
    ## resulting in N = [N_qq+N_qs+N_sq+N_ss Nqo+Nso; (Nqo+Nso)^T N_oo]
    N_adapted_indices = _change_level_value(
        N, "vlbi2satellite", "vlbi", "Technique", 1, 1
    )
    N_qq = N_adapted_indices.loc[mask_q, mask_q]
    N_ss = N_adapted_indices.loc[mask_s, mask_s]
    N_qs = N_adapted_indices.loc[mask_q, mask_s]

    N_qo = N_adapted_indices.loc[mask_q, ~mask_xyz]
    N_so = N_adapted_indices.loc[mask_s, ~mask_xyz]

    N_oo = N_adapted_indices.loc[~mask_xyz, ~mask_xyz]

    TtNT = N_qq.add(N_qs).add(N_qs.T).add(N_ss)
    TtNS = N_qo.add(N_so)
    StNT = (N_qo.add(N_so)).T
    StNS = N_oo

    N_tilde = pd.concat(
        [pd.concat([TtNT, TtNS], axis=1), pd.concat([StNT, StNS], axis=1)], axis=0
    )

    b_adapted_indices = _change_level_value(
        b, "vlbi2satellite", "vlbi", "Technique", 1, 0
    )
    b_q = b_adapted_indices.loc[mask_q]
    b_s = b_adapted_indices.loc[mask_s]
    b_o = b_adapted_indices.loc[~mask_xyz]

    Ttb = b_q.add(b_s)
    Stb = b_o

    b_tilde = pd.concat([Ttb, Stb], axis=0)

    # save adapted NEQ
    csess.N = N_tilde
    csess.b = b_tilde

    # save session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "wb") as file:
        pickle.dump(csess, file)


def _change_level_value(p, pattern, replace, level, flag_index, flag_column):
    """This function is used to change level values within a pd.MultiIndex.

    :param p: parameter (matrix, vector) with MultiIndex
    :type p: pd.Series/pd.DataFrame
    :param pattern: pattern to be replaced
    :type pattern: str
    :param replace: replace string
    :type replace: str
    :param level: MultiIndex level
    :type level: str
    :param flag_index: check indices
    :type flag_index: 0 or 1
    :param flag_column: check columns
    :type flag_column: 0 or 1

    :return: parameter with adjusted MultiIndex
    :rtype: pd.Series/pd.DataFrame

    External calls:
    Generated by: Lisa Kern, 10-2025
    Updates:
    """
    # change indices
    if flag_index:
        p = p.rename(
            index=lambda s: (re.sub(pattern, replace, s) if isinstance(s, str) else s),
            level=level,
        )

    if flag_column:
        p = p.rename(
            columns=lambda s: (
                re.sub(pattern, replace, s) if isinstance(s, str) else s
            ),
            level=level,
        )
    return p


def reverseCalibration(out_path):
    """This function is used to reverse/back out of calibrations from the right-hand side vector, e.g., loading effects.

    :param out_path: output path
    :type out_path: string

    External calls:
    Generated by: Lisa Kern, 10-2024
    Updates:
    """

    path = common.OUT_PATH / out_path / "CACHE"
    sessions = os.listdir(path)

    with concurrent.futures.ProcessPoolExecutor() as executor:
        executor.map(
            _reverseCalibration_per_session,
            [x for x in sessions],
            itertools.repeat(path),
        )


def _reverseCalibration_per_session(
    sess,
    out_path,
):
    # read session file
    with open(os.path.join(out_path, sess), "rb") as file:
        csess = pickle.load(file)

    # check if session has calibration vector
    if len(csess.b_cal_loading) == len(csess.b):
        csess.b = csess.b.subtract(
            csess.b_cal_loading
        )  # remove calibrations from right-hand side vector per session

    # save session file
    del csess.b_cal_loading
    with open(out_path / sess, "wb") as file:
        pickle.dump(csess, file)


def applyNTLcorrections(
    TECH_sessions,
    NTLresolution,
    ParamCS,
    PathCS,
):
    """This function is used to apply NTL corrections to the right-hand side vector and lTPl value. Corrections are
    available for atmospheric, hydrology and oceanic effects.

    :param TECH_sessions: objects of class Session
    :type TECH_sessions: dictionary of objects
    :param NTLresolution: resolution of NTL corrections
    :type NTLresolution: dictionary
    :param ParamCS: parameter of combined solution
    :type ParamCS: dictionary
    :param PathCS: paths of combined solution
    :type PathCS: dictionary

    External calls:
    Generated by: Lisa Kern, 10-2024
    Updates:
    """

    path = common.OUT_PATH / PathCS["path_out"] / "CACHE"
    sessions = os.listdir(path)

    col = []
    if ParamCS["station_reduce_externalNTLcorrectionsATM"]:
        col.append("ATM")
    if ParamCS["station_reduce_externalNTLcorrectionsHYD"]:
        col.append("HYD")
    if ParamCS["station_reduce_externalNTLcorrectionsOCN"]:
        col.append("OCN")

    path2ntl = PathCS["path_station_ntlcorr"] + "/ntl_xyz.db"

    # connect to NTSL database
    connection = sqlite3.connect(path2ntl)
    available_epochs = pd.read_sql("SELECT RefEpoch FROM dataset", connection)
    connection.close()

    start_time = time.time()
    iter_sessions = list(TECH_sessions["all"]["sessions"].keys())
    sess_epochs = TECH_sessions["all"]["sessions"]
    with concurrent.futures.ProcessPoolExecutor() as executor:
        result = executor.map(
            _applyNTLcorrections_per_session,
            itertools.repeat(path2ntl),
            itertools.repeat(col),
            itertools.repeat(available_epochs),
            [x for x in sessions],
            [x for x in sess_epochs.values()],
            itertools.repeat(NTLresolution),
            itertools.repeat(PathCS["path_out"]),
            list(range(1, len(iter_sessions) + 1)),
            itertools.repeat(len(iter_sessions) + 1),
        )
    result = list(result)
    stations_noNTL = list(set([x for sub in result for x in sub]))
    if len(stations_noNTL) > 0:
        LOG.warning(
            common.WARNING_COLOR[0]
            + "\tNo NTSL correction found for station "
            + ", ".join(stations_noNTL)
            + common.WARNING_COLOR[1]
        )

    LOG.info(
        f"--- The application of NTL corrections took %s seconds (%s s per session)! ---"
        % (
            round(time.time() - start_time, 2),
            round((time.time() - start_time) / len(sessions), 2),
        )
    )


def _applyNTLcorrections_per_session(
    path2ntl,
    col,
    available_epochs,
    sess,
    sess_epochs,
    NTLresolution,
    out_path,
    current_number_of_session,
    max_number_of_sessions,
):
    # print progress
    milestones = max_number_of_sessions * np.arange(0, 1.1, 0.1)
    milestones = list(milestones.astype(int))
    if current_number_of_session in milestones:
        LOG.info(
            f"\t{milestones.index(current_number_of_session) * 10} % of NTL corrections applied ..."
        )

    # read session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "rb") as file:
        csess = pickle.load(file)

    # start connection with database
    connection = sqlite3.connect(path2ntl)

    sess_stations = list(
        set(csess.b.xs("STAX", level="Type").index.get_level_values("Code"))
    )
    mid_sess = sess_epochs[1] + (sess_epochs[2] - sess_epochs[1]) / 2

    # extract values within buffer
    interpolate_epochs_num = 2  # x epochs before and after (independent of resolution)
    nearest_epoch = np.argmin(np.abs(available_epochs - mid_sess))
    buffer = 20
    start_epoch = max(0, nearest_epoch - int(buffer))  # avoid negative index
    end_epoch = min(len(available_epochs) - 1, nearest_epoch + int(buffer))

    epochs = available_epochs.values[int(start_epoch) : int(end_epoch) + 1]
    epochs = [t[0] for t in epochs]
    epochs_str = ", ".join(map(str, epochs))

    corrections_at_epochs = pd.read_sql(
        f"SELECT * FROM dataset WHERE RefEpoch IN ({epochs_str})", connection
    )
    connection.close()

    # calculate Lagrange interpolation
    corrections_at_refepoch = pd.DataFrame([], columns=corrections_at_epochs.columns)

    for s in set(corrections_at_epochs["Code"].values):
        corrections_at_station = corrections_at_epochs[
            corrections_at_epochs["Code"] == s
        ]
        c = _cubic_spline_interpolation(
            corrections_at_station, mid_sess, interpolate_epochs_num
        )
        corrections_at_refepoch = pd.concat([corrections_at_refepoch, c], axis=0)

        # check interpolation
        check = 0
        if check:
            color = ["blue", "green", "yellow"]
            for tmp in list(NTLresolution.keys()):
                for i_t, t in enumerate(["_X", "_Y", "_Z"]):
                    tmp = tmp.split("_")[0] + t
                    val = corrections_at_station[tmp][
                        corrections_at_station[tmp].notna()
                    ]
                    ep = corrections_at_station["RefEpoch"][
                        corrections_at_station[tmp].notna()
                    ]
                    plt.plot(
                        ep,
                        val,
                        label=tmp + " (available values)",
                        color=common.TU_color[color[i_t]],
                    )
                    plt.scatter(
                        c["RefEpoch"],
                        c[tmp],
                        label=tmp + " (interpolated values - cubic spline)",
                        color=common.TU_color[color[i_t]],
                    )
                    plt.xlabel("MJD")
                    plt.ylabel("NTL correction [m]")
                    plt.legend()
                plt.show()

    # calculate sum of corrections
    new_index = ["calc_SUM_X", "calc_SUM_Y", "calc_SUM_Z"]
    for t, ni in zip(["_X", "_Y", "_Z"], new_index):
        col_xyz = [tt + t for tt in col]
        corrections_at_refepoch[ni] = corrections_at_refepoch[col_xyz].sum(axis=1)

    dx_NTL = pd.Series(0, index=csess.b.index)

    est_from_satobs = "vlbi2satellite" in csess.b.index.get_level_values("Technique")
    technique = csess.b[
        csess.b.index.get_level_values("Technique") != "vlbi2satellite"
    ].index.get_level_values("Technique")[0]

    sta_no_ntl = []
    for sta in sess_stations:
        search4sta = sta
        if search4sta not in corrections_at_refepoch["Code"].values:
            ## search for colocated station
            locID = sta[0:5]
            coloc_sta = corrections_at_refepoch["Code"].values[
                [t[0:5] == locID for t in corrections_at_refepoch["Code"].values]
            ]
            coloc_sta = sorted(list(coloc_sta))
            if len(coloc_sta) != 0:
                search4sta = coloc_sta[0]

        if search4sta in corrections_at_refepoch["Code"].values:
            dx = corrections_at_refepoch[corrections_at_refepoch["Code"] == search4sta][
                "calc_SUM_X"
            ].values
            dy = corrections_at_refepoch[corrections_at_refepoch["Code"] == search4sta][
                "calc_SUM_Y"
            ].values
            dz = corrections_at_refepoch[corrections_at_refepoch["Code"] == search4sta][
                "calc_SUM_Z"
            ].values

            dx_NTL.loc[(technique, "STAX", sta)] = dx
            dx_NTL.loc[(technique, "STAY", sta)] = dy
            dx_NTL.loc[(technique, "STAZ", sta)] = dz
            if est_from_satobs:
                dx_NTL.loc[("vlbi2satellite", "STAX", sta)] = dx
                dx_NTL.loc[("vlbi2satellite", "STAY", sta)] = dy
                dx_NTL.loc[("vlbi2satellite", "STAZ", sta)] = dz
        else:
            sta_no_ntl.append(sta)

    # apply corrections to NEQ
    tmp = csess.N.dot(dx_NTL).subtract(2 * csess.b)
    csess.b = csess.b.subtract(csess.N.dot(dx_NTL))
    csess.lTPl = csess.lTPl + dx_NTL.dot(tmp)

    # save session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "wb") as file:
        pickle.dump(csess, file)

    return list(set(sta_no_ntl))


def _cubic_spline_interpolation(group, refepoch, buffer4interp):
    # create result dataframe
    result = pd.DataFrame(np.zeros([1, len(group.columns)]), columns=group.columns)
    result["Code"] = group["Code"].values[0]
    result["RefEpoch"] = refepoch
    group = group.sort_values("RefEpoch")

    col = list(group.columns.values)
    col.remove("Code")
    col.remove("RefEpoch")

    # perform interpolation per column
    for c in col:
        pertype = group[["RefEpoch", c]]
        pertype = pertype[pertype[c].notna()]
        pertype.reset_index()

        # find nearest epoch and extract interpolation epochs (buffer)
        idx = np.argmin(np.abs(pertype["RefEpoch"] - refepoch))

        if pertype["RefEpoch"].iloc[idx] - refepoch > 0:
            n_before, n_after = buffer4interp, buffer4interp - 1
        elif pertype["RefEpoch"].iloc[idx] - refepoch < 0:
            n_before, n_after = buffer4interp - 1, buffer4interp
        else:
            n_before, n_after = buffer4interp, buffer4interp

        startidx = idx - n_before
        endidx = idx + n_after + 1
        pertype_selected = pertype.iloc[startidx:endidx]

        # perform interpolation
        lp = sc.interpolate.CubicSpline(
            pertype_selected["RefEpoch"].values, pertype_selected[c].values
        )
        result[c] = lp(refepoch)

    return result


def changeUNIT(
    COMB_x0,
    indices,
    scaling,
    out_path,
) -> dict:
    """This function is used to scale parameter (change units, ...) within the NEQ systems.

    :param COMB_x0: a priori vector
    :type COMB_x0: pandas Series
    :param indices: affected indices (list of Types, e.g., ["STAX", "STAY", "STAZ"])
    :type indices: list
    :param scaling: scaling value
    :type scaling: float
    :param out_path: output path
    :type out_path: string

    External calls:
    Generated by: Lisa Kern, 08-2024
    Updates:
    """

    path = common.OUT_PATH / out_path / "CACHE"
    sessions = os.listdir(path)

    with concurrent.futures.ProcessPoolExecutor() as executor:
        executor.map(
            _changeUNIT_per_session,
            [x for x in sessions],
            itertools.repeat(indices),
            itertools.repeat(scaling),
            itertools.repeat(out_path),
        )

    # scaling of x0
    indices_x0 = COMB_x0.index
    for ind in indices:
        mask_ind = indices_x0[indices_x0.get_level_values("Type") == ind]
        for i in mask_ind:
            COMB_x0.loc[i] = COMB_x0.loc[i] * scaling

    return COMB_x0


def _changeUNIT_per_session(sess, indices, scaling, out_path):
    # read session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "rb") as file:
        csess = pickle.load(file)

    # form scaling matrix R for NEQ
    indices_neq = csess.N.index
    R_NEQ = np.eye(csess.N.shape[0], csess.N.shape[0])
    R_NEQ = pd.DataFrame(R_NEQ, index=indices_neq, columns=indices_neq)
    R_NEQ = R_NEQ.sort_index()

    for ind in indices:
        mask_ind = indices_neq[indices_neq.get_level_values("Type") == ind]
        for i in mask_ind:
            R_NEQ.loc[i, i] = scaling

    T_NEQ = R_NEQ

    # apply scaling to NEQ
    csess.N = T_NEQ.transpose().dot(csess.N).dot(T_NEQ)
    csess.b = T_NEQ.transpose().dot(csess.b)

    # save session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "wb") as file:
        pickle.dump(csess, file)


def expandNEQ_motion(
    TRForCRF,
    COMB_x0,
    COMB_sessions,
    reference_epochs,
    flag_linear_motion,
    flag_harmonic_motion,
    harmonic_variations_stations,
    harmonic_variations,
    out_path,
) -> tuple[dict, dict, dict]:
    """This function is used to introduce/add the station or source motion information to the N-, b-matrices and x0.

    :param TRForCRF: "TRF" or "CRF"
    :type TRForCRF: str
    :param COMB_x0: a priori vector
    :type COMB_x0: pandas Series
    :param COMB_sessions: objects of class Session
    :type COMB_sessions: dictionary of objects
    :param reference_epochs: reference epochs of apriori TRF and final TRF
    :type reference_epochs: list
    :param flag_linear_motion: if linear motion should be estimated
    :type flag_linear_motion: 0 or 1
    :param flag_harmonic_motion: if harmonic motion should be estimated
    :type flag_harmonic_motion: 0 or 1
    :param harmonic_variations: stations for which seasonal variations should be estimated
    :type harmonic_variations: list
    :param harmonic_variations_stations: information on seasonal variations of station coordinates (if to-be estimated)
    :type harmonic_variations_stations: dict
    :param out_path: output path
    :type out_path: string

    :return: a priori values with added velocities
    :rtype: pd.Series

    External calls:
    Generated by: Lisa Kern, 10-2022
    Updates:
    """

    if TRForCRF == "TRF":
        if flag_linear_motion and flag_harmonic_motion:
            LOG.debug(
                "\t... adding linear and harmonic station motion information to NEQs"
            )
        elif flag_linear_motion:
            LOG.debug("\t... adding linear station motion information to NEQs")
        elif flag_harmonic_motion:
            LOG.debug("\t... adding harmonic station motion information to NEQs")
    elif TRForCRF == "CRF" and flag_linear_motion:
        LOG.debug("\t... adding linear source motion information to NEQs")
    else:
        exit()

    path = common.OUT_PATH / out_path / "CACHE"
    sessions = os.listdir(path)

    # check time span of combined solution
    sess_epochs = np.array(list(COMB_sessions["all"]["sessions"].values()))
    time_span = (max(sess_epochs[:, 0]) - min(sess_epochs[:, 0])) / 365  # in years

    if TRForCRF == "TRF" and time_span < 2.5:
        LOG.warning(
            common.WARNING_COLOR[0]
            + "\tSolution is not covering a reasonable time span for estimating station motion (<2.5 years)!"
            + common.WARNING_COLOR[1]
        )

    # session-wise expansion of NEQ
    with concurrent.futures.ProcessPoolExecutor() as executor:
        result = executor.map(
            _motion_transformation_per_session,
            [x for x in sessions],
            itertools.repeat(TRForCRF),
            itertools.repeat(COMB_x0),
            itertools.repeat(reference_epochs),
            [COMB_sessions["all"]["sessions"][x][0] for x in sessions],
            itertools.repeat(flag_linear_motion),
            itertools.repeat(flag_harmonic_motion),
            itertools.repeat(harmonic_variations_stations),
            itertools.repeat(harmonic_variations),
            itertools.repeat(out_path),
            list(range(1, len(sessions) + 1)),
            itertools.repeat(len(sessions) + 1),
        )
    result = list(result)
    for q0 in result:
        COMB_x0 = pd.concat([COMB_x0, q0[~q0.index.isin(COMB_x0.index)]])
    return COMB_x0


def _motion_transformation_per_session(
    sess,
    TRForCRF,
    x0,
    reference_epochs,
    sess_epoch,
    flag_linear_motion,
    flag_harmonic_motion,
    harmonic_variations_stations,
    harmonic_variations,
    out_path,
    current_number_of_session,
    max_number_of_sessions,
) -> tuple[pd.Series]:
    """perform transformation for the expansion of NEQ by linear motion for single session.

    :param TRForCRF: "TRF" or "CRF"
    :type TRForCRF: str
    :param x0: a priori vector
    :type x0: pandas Series
    :param reference_epochs: reference epochs of apriori TRF and final TRF
    :type reference_epochs: list
    :param sess_epoch: reference epoch of session (midnight of session) [in mjd]
    :type sess_epoch: int
    :param flag_linear_motion: if linear motion should be estimated
    :type flag_linear_motion: 0 or 1
    :param flag_harmonic_motion: if harmonic motion should be estimated
    :type flag_harmonic_motion: 0 or 1
    :param harmonic_variations_stations: stations for which seasonal variations should be estimated
    :type harmonic_variations_stations: list
    :param harmonic_variations: information on seasonal variations of station coordinates (if to-be estimated)
    :type harmonic_variations: dict
    :param out_path: output path
    :type out_path: string
    :param current_number_of_session: number of session
    :type current_number_of_session: int
    :param max_number_of_sessions: number of session
    :type max_number_of_sessions: int

    :return: additional a priori values
    :rtype: pd.Series

    External calls:
    Generated by: Lisa Kern, 10-2023
    Updates:
    """

    # print progress
    milestones = max_number_of_sessions * np.arange(0, 1.1, 0.1)
    milestones = list(milestones.astype(int))
    if current_number_of_session in milestones:
        LOG.info(
            f"\t{milestones.index(current_number_of_session) * 10} % of NEQ expanded ..."
        )

    # read session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "rb") as file:
        csess = pickle.load(file)

    # generate transformation matrix S and get a priori values of added parameters q0
    apriori_refep = reference_epochs[0]
    new_refep = reference_epochs[1]

    ## empty matrices for linear+harmonic motion
    tmp = pd.MultiIndex.from_tuples([], names=CI)
    S_linear, q0_linear, ut_index_linear = (
        pd.DataFrame(index=tmp, columns=tmp),
        pd.Series(index=tmp),
        [],
    )
    S_harmonic, q0_harmonic, ut_index_harmonic = (
        pd.DataFrame(index=tmp, columns=tmp),
        pd.Series(index=tmp),
        [],
    )
    if flag_linear_motion:
        (
            S_linear,
            q0_linear,
            ut_index_linear,
        ) = _linear_motion_transformation_matrix_per_session(
            TRForCRF, csess.N, x0, new_refep, sess_epoch
        )
    ## harmonic motion
    if flag_harmonic_motion:
        (
            S_harmonic,
            q0_harmonic,
            ut_index_harmonic,
        ) = _harmonic_motion_transformation_matrix_per_session(
            csess.N,
            x0,
            new_refep,
            sess_epoch,
            harmonic_variations_stations,
            harmonic_variations,
        )

    if flag_linear_motion == 0 and flag_harmonic_motion == 1:
        print(
            common.WARNING_COLOR[0]
            + "Solutions where no linear motion but harmonic seasonal variations were estimated "
            "showed to have a systematic offset in phi of any multiple of 70° in comparison to "
            "VieVS!" + common.WARNING_COLOR[1]
        )

    # combine motions - if necessary
    S = pd.concat([S_linear, S_harmonic], axis=1)
    q0 = pd.concat([q0_linear, q0_harmonic])
    ut_index = list(set(ut_index_linear + ut_index_harmonic))

    if S.size != 0:
        # extend NEQ and x0
        NS = csess.N.dot(S)
        StN = S.transpose().dot(csess.N)

        Nx = csess.N.filter(ut_index, axis=0).filter(ut_index, axis=1)
        Sx = S.filter(ut_index, axis=0)
        StNS = Sx.transpose().dot(Nx).dot(Sx)
        N_tilde = pd.concat(
            [pd.concat([csess.N, NS], axis=1), pd.concat([StN, StNS], axis=1)], axis=0
        )

        bx = csess.b.filter(ut_index, axis=0)
        Stb = Sx.transpose().dot(bx)
        b_tilde = pd.concat([csess.b, Stb.squeeze()])

        # adjust reference epoch in NEQ (if necessary)
        if apriori_refep != new_refep:
            if not N_tilde.columns.equals(N_tilde.index) and N_tilde.columns.equals(
                b_tilde.index
            ):
                exit()
            mask = (
                N_tilde.index.get_level_values("Type").isin(
                    ["STAX", "STAY", "STAZ", "VELX", "VELY", "VELZ"]
                )
            ) & (N_tilde.index.get_level_values("Ref_Epoch") == apriori_refep)
            N_tilde, new_indices = _adjust_multiindex_in_matrix(
                N_tilde, "Ref_Epoch", apriori_refep, new_refep, mask
            )
            b_tilde = pd.Series(b_tilde.values, index=new_indices)

        q0 = q0.squeeze()

        csess.N = N_tilde
        csess.b = b_tilde

    # save session file
    with open(common.OUT_PATH / out_path / "CACHE" / sess, "wb") as file:
        pickle.dump(csess, file)

    return q0


def _linear_motion_transformation_matrix_per_session(
    TRForCRF, N, x0, t0_mjd, ti_mjd
) -> tuple[pd.DataFrame, pd.Series, list]:
    """Create transformation matrix for the expansion of NEQ by linear motion for single session.

    :param TRForCRF: "TRF" or "CRF"
    :type TRForCRF: str
    :param N: normal equation matrix
    :type N: Dataframe
    :param x0: session information
    :type x0: Session object
    :param t0_mjd: reference epoch for velocity estimation [in mjd]
    :type t0_mjd: int/float
    :param ti_mjd: reference epoch of session (midnight of session) [in mjd]
    :type ti_mjd: int/float

    :return: transformation matrix S, additional a priori values q0 and list of affected parameter
    :rtype: pandas DataFrame, Series, list

    External calls:
    Generated by: Lisa Kern, 10-2023
    Updates:
    """

    # check if station or source velocities should be added (define indices and reference epoch)
    if TRForCRF == "TRF":
        search_index = ["STAX", "STAY", "STAZ"]
        add_index = ["VELX", "VELY", "VELZ"]
    elif TRForCRF == "CRF":
        search_index = ["RS_RA", "RS_DE"]
        add_index = ["RS_RAR", "RS_DER"]
        # t0_mjd = transform.datetime2mjd(datetime.datetime(t0_yr, 1, 1))
    else:
        raise RuntimeError

    N_affected = N[N.index.get_level_values("Type").isin(search_index)].index
    u_affected = len(N_affected)

    u_add = len(N[N.index.get_level_values("Type") == search_index[0]]) * len(
        add_index
    )  # number of to be added parameters

    # generate transformation matrix S and get a priori values of added parameters q0
    S = pd.DataFrame(
        np.zeros([u_affected, u_add]), index=N_affected
    )  # transformation matrix S
    q0 = pd.Series(np.zeros(u_add))  # additional parameters = velocities at t0

    q0_index = []  # additional a priori values
    ut_index = []  # affected parameter ut (= coordinates)
    tmp_index = (
        0  # temporary index of additional parameters (is then replaced with q0_index)
    )
    dt = (
        ti_mjd - t0_mjd
    )  # delta time (t0 = reference epoch selected by user, ti = midnight of beginning of session day)

    for line in N.index:
        if line[CI.index("Type")] == search_index[0]:
            if TRForCRF == "TRF":
                Si_indices = [
                    line,
                    _change_index_in_multiindex(line, "Type", search_index[1]),
                    _change_index_in_multiindex(line, "Type", search_index[2]),
                ]
            else:
                Si_indices = [
                    line,
                    _change_index_in_multiindex(line, "Type", search_index[1]),
                ]

            # get a priori information (station or source object)
            Si = _transformation_matrix_linear_motion(dt, len(add_index))

            ## generate new indices, collect q0
            for i, ai in enumerate(add_index):
                u_index_full = _change_index_in_multiindex(line, "Type", add_index[i])
                u_index_full = _change_index_in_multiindex(
                    u_index_full, "Ref_Epoch", t0_mjd
                )
                if TRForCRF == "TRF":
                    q0.loc[tmp_index + i] = x0.loc[u_index_full]

                q0_index.append(u_index_full)
            S.loc[Si_indices, tmp_index : tmp_index + len(add_index) - 1] = Si

            ut_index.extend(Si_indices)
            tmp_index = tmp_index + len(add_index)

    # replace temporary indices with correct ones
    q0_index = pd.MultiIndex.from_tuples(q0_index, names=CI)
    q0 = q0.set_axis(q0_index)
    S = S.set_axis(q0_index, axis=1)
    S = S.reindex(index=N.index, fill_value=0)

    return S, q0, ut_index


def _harmonic_motion_transformation_matrix_per_session(
    N,
    x0,
    t0_mjd,
    ti_mjd,
    harmonic_variations_stations,
    harmonic_variations,
) -> tuple[pd.DataFrame, pd.Series, list]:
    """Create transformation matrix for the expansion of NEQ by linear-trigonometric motion for single session.

    :param N: normal equation matrix
    :type N: pandas DataFrame
    :param x0: a priori vector
    :type x0: pandas Series
    :param t0_mjd: reference epoch for velocity estimation [in mjd]
    :type t0_mjd: int/float
    :param ti_mjd: reference epoch of session (midnight of session) [in mjd]
    :type ti_mjd: int/float
    :param harmonic_variations_stations: stations for which seasonal variations are be estimated
    :type harmonic_variations_stations: list
    :param harmonic_variations: information on seasonal variations of station coordinates (if to-be estimated)
    :type harmonic_variations: dict

    :return: transformation matrix S, additional a priori values q0 and list of affected parameter
    :rtype: pandas DataFrame, Series, list

    External calls:
    Generated by: Lisa Kern, 10-2023
    Updates:
    """

    # define new indices
    search_index = ["STAX", "STAY", "STAZ"]
    add_index = [  # sorting order!
        "ARCsa",  # seasonal harmonic variations in station position
        "ARCa",
        "ARSsa",
        "ARSa",
        "AECsa",
        "AECa",
        "AESsa",
        "AESa",
        "ANCsa",
        "ANCa",
        "ANSsa",
        "ANSa",
    ]

    # periods of annual/ semi-annual signal
    P_sa = harmonic_variations["period_sol"][0]
    P_a = harmonic_variations["period_sol"][1]

    u = len(N)  # number of unknowns
    tmp = N[N.index.get_level_values("Type") == search_index[0]]
    u_add = tmp[
        tmp.index.get_level_values("Code").isin(harmonic_variations_stations)
    ].shape[0] * len(
        add_index
    )  # number of to be added parameters

    # generate transformation matrix S and get a priori values of added parameters q0
    S = pd.DataFrame(np.zeros([u, u_add]), index=N.columns)  # transformation matrix S
    q0 = pd.Series(np.zeros(u_add))  # additional parameters = velocities at t0

    q0_index = []  # additional a priori values
    ut_index = []  # affected parameter ut (= coordinates)
    tmp_index = (
        0  # temporary index of additional parameters (is then replaced with q0_index)
    )
    dt = (
        ti_mjd - t0_mjd
    )  # delta time (t0 = reference epoch selected by user, ti = midnight of beginning of session day)

    for line in N.index:
        if (line[CI.index("Type")] == search_index[0]) and (
            line[CI.index("Code")] in harmonic_variations_stations
        ):
            Si_indices = [
                line,
                _change_index_in_multiindex(line, "Type", search_index[1]),
                _change_index_in_multiindex(line, "Type", search_index[2]),
            ]

            # get transformation matrix for cosine/ sine, annual/ semi-annual amplitudes
            Si = _transformation_matrix_harmonic_variation(
                line,
                x0.loc[x0.index.get_level_values("Code") == line[CI.index("Code")]],
                [P_sa, P_a],
                dt,
            )

            ## generate new indices, collect q0
            for i, ai in enumerate(add_index):
                u_index_full = _change_index_in_multiindex(line, "Type", add_index[i])
                q0_index.append(u_index_full)
            S.loc[Si_indices, tmp_index : tmp_index + len(add_index) - 1] = Si

            ut_index.extend(Si_indices)
            tmp_index = tmp_index + len(add_index)
    # replace temporary indices with correct ones
    q0_index = pd.MultiIndex.from_tuples(q0_index, names=CI)
    q0 = q0.set_axis(q0_index)
    S = S.set_axis(q0_index, axis=1)
    return S, q0, ut_index


def _transformation_matrix_linear_motion(dt, sizeSi):
    """This function generates the station-wise transformation matrix for the expansion of N by a linear motion.

    :param dt: delta time in days
    :type dt: float
    :param sizeSi: size of transformation matrix
    :type sizeSi: int

    :return: transformation matrix S
    :rtype: numpy array

    External calls:
    Generated by: Lisa Kern, 11-2023
    Updates:
    """
    dt_yr = dt / 365.25  # transform to dt [years]
    Si = np.identity(sizeSi) * dt_yr
    return Si


def _transformation_matrix_harmonic_variation(line, x0, P_sa_a, dt):
    """This function generates the station-wise transformation matrix for the expansion of N by a linear motion and
    annual/semi-annual, cosine/sine amplitudes in REN system.

    :param line: current index
    :type line: tuple
    :param x0: a priori values from reference frame
    :type x0: Dataframe
    :param P_sa_a: periods of semi-annual and annual signal
    :type P_sa_a: list
    :param dt: delta time in days
    :type dt: float

    :return: transformation matrix S with ["ARCsa", "ARCa","ARSsa","ARSa","AECsa","AECa","AESsa","AESa","ANCsa",
    "ANCa","ANSsa","ANSa"]
    :rtype: numpy array

    External calls:
    Generated by: Lisa Kern, 11-2023
    Updates:
    """
    # get ellipsoidal coordinates for transformation of XYZ-REN
    ell = transform_coord.xyz2ell(
        [
            x0.loc[line],
            x0.loc[_change_index_in_multiindex(line, "Type", "STAY")],
            x0.loc[_change_index_in_multiindex(line, "Type", "STAZ")],
        ]
    )
    phi, lam = ell[0], ell[1]

    # prepare transformation matrix (rotation)
    R_ren2xyz = np.array(
        [
            [
                np.cos(phi) * np.cos(lam),
                np.cos(phi) * np.sin(lam),
                np.sin(phi),
            ],
            [
                -np.sin(lam),
                np.cos(lam),
                0,
            ],
            [-np.sin(phi) * np.cos(lam), -np.sin(phi) * np.sin(lam), np.cos(phi)],
        ]
    )

    # transformation matrices per station
    P_sa, P_a = P_sa_a[0], P_sa_a[1]
    cosPsa = np.cos((dt / P_sa) * 2 * np.pi)
    cosPa = np.cos((dt / P_a) * 2 * np.pi)
    sinPsa = np.sin((dt / P_sa) * 2 * np.pi)
    sinPa = np.sin((dt / P_a) * 2 * np.pi)

    pACr = np.array([[cosPsa, 0, 0], [cosPa, 0, 0]]).dot(R_ren2xyz)
    pASr = np.array([[sinPsa, 0, 0], [sinPa, 0, 0]]).dot(R_ren2xyz)

    pACe = np.array([[0, cosPsa, 0], [0, cosPa, 0]]).dot(R_ren2xyz)
    pASe = np.array([[0, sinPsa, 0], [0, sinPa, 0]]).dot(R_ren2xyz)

    pACn = np.array([[0, 0, cosPsa], [0, 0, cosPa]]).dot(R_ren2xyz)
    pASn = np.array([[0, 0, sinPsa], [0, 0, sinPa]]).dot(R_ren2xyz)

    Si_Ar = np.concatenate([pACr, pASr], axis=0)
    Si_Ae = np.concatenate([pACe, pASe], axis=0)
    Si_An = np.concatenate([pACn, pASn], axis=0)
    Si = np.concatenate([Si_Ar, Si_Ae, Si_An], axis=0)
    Si = Si.transpose()

    return Si


def _adjust_multiindex_in_matrix(
    matrix, level, cur_indices, new_indices, condition_mask
):
    # check for pandas Series or DataFrame
    flag_matrix = 0
    if len(matrix.shape) == 2:
        flag_matrix = 1

    # get current indices
    indices = matrix.index

    if flag_matrix == 1:
        if not indices.equals(matrix.columns):
            LOG.error(
                common.ERROR_COLOR[0]
                + f"\t_adjust_multiindex_in_matrix: an error occurred in line {traceback.extract_tb(sys.exc_info()[2])[-1].lineno}!"
                + common.ERROR_COLOR[1]
            )

    cur_indices = [cur_indices] if isinstance(cur_indices, float) else cur_indices
    new_indices = [new_indices] if isinstance(new_indices, float) else new_indices

    # replace indices
    indices = list(indices)
    i_level = CI.index(level)
    for i_line, line in enumerate(indices):
        if condition_mask[i_line]:
            line = list(line)
            if line[i_level] in cur_indices:
                ci = cur_indices.index(line[i_level])
                line[i_level] = new_indices[ci]
                indices[i_line] = tuple(line)

    indices = pd.MultiIndex.from_tuples(indices, names=CI)

    # generate matrix with new indices
    if flag_matrix == 1:
        matrix = pd.DataFrame(matrix.values, index=indices, columns=indices)
    else:
        matrix = pd.Series(matrix.values, index=indices)

    return matrix, indices


def reduce_stackNEQ(
    COMB_sessions, index_est, index_red, index_fix, ParamCS, PathCS
) -> tuple[pd.DataFrame, pd.Series, float, dict, int, int, int, list]:
    """This function is used to split the NEQs in two parts: (1) the global parameters and (2) the session-wise
    reduced parameter and form the reduced normal equation system for stacking. If necessary, N21, N22 and b2
    are saved for the calculation of the backward solution.

    :param COMB_sessions: objects of class Session
    :type COMB_sessions: dictionary of objects
    :param index_est: indices of parameters which are estimated
    :type index_est: list of tuples
    :param index_red: indices of parameters which are reduced
    :type index_red: list of tuples
    :param index_fix: indices of parameters which are fixed
    :type index_fix: list of tuples
    :param ParamCS: parameter of combined solution
    :type ParamCS: dictionary
    :param PathCS: paths of combined solution
    :type PathCS: dictionary

    :return: reduced normal equation matrices, right hand side vectors and lTPl values
    :rtype: dictionary
    :return: updated COMB_sessions (data for backward solution [N22, invN22, N21, N12, b2, lTPl] added)
    :rtype: dictionary of objects
    :return: number of all reduced parameters
    :rtype: integer

    External calls:
    Generated by: Lisa Kern, 09-2022
    Updates:
    """
    number_estimated_parameters = len(index_est)

    number_reduced_parameters, number_fixed_parameters = 0, 0
    index_est_mi = pd.MultiIndex.from_tuples(index_est, names=CI)
    index_red_mi = pd.MultiIndex.from_tuples(index_red, names=CI)
    index_fix_mi = pd.MultiIndex.from_tuples(index_fix, names=CI)
    N_stack = pd.DataFrame(
        np.zeros([len(index_est), len(index_est)]),
        index=index_est_mi,
        columns=index_est_mi,
    )
    b_stack = pd.Series(np.zeros(len(index_est)), index=index_est_mi)
    lTPl_stack = 0.0
    singularN22 = []
    start_time = time.time()

    # session-wise reduction of N, b and lTPl
    reduce_formal_error = {
        "station_reduce_formal_error": ParamCS["station_reduce_formal_error"],
        "source_reduce_formal_error": ParamCS["source_reduce_formal_error"],
    }

    path = common.OUT_PATH / PathCS["path_out"] / "CACHE"
    sessions = os.listdir(path)

    with concurrent.futures.ProcessPoolExecutor() as executor:
        result = executor.map(
            _reduction_per_session,
            [x for x in sessions],
            itertools.repeat(index_est_mi),
            itertools.repeat(index_red_mi),
            itertools.repeat(index_fix_mi),
            itertools.repeat(reduce_formal_error),
            itertools.repeat(ParamCS["est_backward_solution"]),
            itertools.repeat(ParamCS["est_singlesession_solution"]),
            itertools.repeat(PathCS["path_out"]),
            list(range(1, len(sessions) + 1)),
            itertools.repeat(len(sessions) + 1),
        )

    LOG.info(
        f"--- The reduction took %s seconds (%s s per session)! ---"
        % (
            round(time.time() - start_time, 2),
            round((time.time() - start_time) / len(sessions), 2),
        )
    )
    result = list(result)

    ## save lTPl values
    with open(
        common.OUT_PATH / PathCS["path_out"] / "lTPl_reduced.txt", "w"
    ) as new_file:
        sorted_pairs = sorted(
            [[t[0], t[1]] for t in result], key=lambda x: x[1], reverse=True
        )
        for t in sorted_pairs:
            new_file.write(t[0] + "\t" + str(t[1]) + "\n")

    # Stacking
    ## stack lTPl, number of reduced and fixed parameters
    start_time = time.time()
    for result_tuple in result:
        if result_tuple[1] != 0.0:
            lTPl_stack += result_tuple[1]
            number_reduced_parameters += result_tuple[2]
            number_fixed_parameters += result_tuple[3]
        else:
            singularN22.append(result_tuple[0])
            del (
                COMB_sessions[result_tuple[0]],
                COMB_sessions["all"]["sessions"][result_tuple[0]],
            )
    del result, result_tuple

    ## stack NEQ
    red_data = glob.glob(
        os.path.join(common.OUT_PATH, PathCS["path_out"], "CACHE_cred", "*")
    )
    for i, Nb in enumerate(red_data):
        # print progress
        milestones = len(red_data) * np.arange(0, 1.1, 0.1)
        milestones = list(milestones.astype(int))
        if i in milestones:
            memory_info = psutil.Process().memory_info().rss / (1024**3)
            LOG.info(
                f"\t{milestones.index(i) * 10} % of NEQs stacked ... (memory used: {memory_info:.3f} GB)"
            )
        Nb_red = pd.read_pickle(Nb)
        N_aligned = Nb_red["N"].reindex(
            index=N_stack.index, columns=N_stack.columns, fill_value=0
        )
        b_aligned = Nb_red["b"].reindex(index=b_stack.index, fill_value=0)
        N_stack = N_stack.add(N_aligned)
        b_stack = b_stack.add(b_aligned)

        del Nb, Nb_red
    if len(red_data) > 0:
        LOG.info(
            f"--- The stacking took %s seconds (%s s per session)! ---"
            % (
                round(time.time() - start_time, 2),
                round((time.time() - start_time) / len(red_data), 2),
            )
        )
    del red_data
    shutil.rmtree(os.path.join(common.OUT_PATH, PathCS["path_out"], "CACHE"))
    shutil.rmtree(os.path.join(common.OUT_PATH, PathCS["path_out"], "CACHE_cred"))

    return (
        N_stack,
        b_stack,
        lTPl_stack,
        COMB_sessions,
        number_estimated_parameters,
        number_reduced_parameters,
        number_fixed_parameters,
        singularN22,
    )


def _reduction_per_session(
    sess: str,
    index_est: pd.MultiIndex,
    index_red: pd.MultiIndex,
    index_fix: pd.MultiIndex,
    red_formal_errors: dict,
    flag_BWS: int,
    flag_SSS: int,
    out_path: str,
    current_number_of_session: int,
    max_number_of_sessions: int,
) -> tuple[str, float, int, int]:
    """Reduce NEQ per single session"""

    # print progress
    milestones = max_number_of_sessions * np.arange(0, 1.1, 0.1)
    milestones = list(milestones.astype(int))
    if current_number_of_session in milestones:
        LOG.info(
            f"\t{milestones.index(current_number_of_session) * 10} % of NEQs reduced ..."
        )

    # load NEQ
    path = common.OUT_PATH / out_path / "CACHE"
    with open(path / sess, "rb") as file:
        csess = pickle.load(file)
    N = csess.N
    b = csess.b

    # splitting matrices for reduction
    index_est_in_N = N.index.intersection(index_est)
    index_red_in_N = N.index.intersection(index_red)
    N_filter_est_0 = N.loc[index_est_in_N]
    N11 = N_filter_est_0.loc[:, index_est_in_N]
    N22 = N.loc[index_red_in_N, index_red_in_N]
    b1 = b.loc[index_est_in_N]
    b2 = b.loc[index_red_in_N]

    number_reduced_parameters = len(N22)
    number_fixed_parameters = sum((1 for ind in index_fix if ind in b.index))
    Nb_red = {}

    # reduction
    if flag_SSS:
        # removing fixed parameters from NEQ
        index_fix = pd.MultiIndex.from_arrays(
            [index_fix.get_level_values(t) for t in ["Technique", "Type", "Code"]],
            names=["Technique", "Type", "Code"],
        ).unique()
        N_index = pd.MultiIndex.from_arrays(
            [N.index.get_level_values(t) for t in ["Technique", "Type", "Code"]],
            names=["Technique", "Type", "Code"],
        )
        b_index = pd.MultiIndex.from_arrays(
            [b.index.get_level_values(t) for t in ["Technique", "Type", "Code"]],
            names=["Technique", "Type", "Code"],
        )
        x0_index = pd.MultiIndex.from_arrays(
            [csess.x0.index.get_level_values(t) for t in ["Technique", "Type", "Code"]],
            names=["Technique", "Type", "Code"],
        )
        N = N.loc[~N_index.isin(index_fix), ~N_index.isin(index_fix)]
        b = b.loc[~b_index.isin(index_fix)]
        csess.x0 = csess.x0.loc[~x0_index.isin(index_fix)]
        lTPl_red = csess.lTPl

        # check for global parameters
        if N11.size != 0:
            LOG.error(
                common.ERROR_COLOR[0]
                + "Single-session solution (no global adjustment) is erroneous, since there are "
                "parameters in N11! Process stops ..." + common.ERROR_COLOR[1]
            )
            exit()

        # save session-wise N, b, vTPv, lTPl and a priori x0 for single-session solution
        sw_sol = SINGLESESSION(
            N,
            b,
            csess.lTPl,
            csess.info.vTPv,
            csess.x0,
        )

        # save data for single-session solution
        with open(common.OUT_PATH / out_path / "CACHE_sw" / sess, "wb") as new_file:
            pickle.dump(sw_sol, new_file)
        del sw_sol
    elif len(N22) == 0:  # no parameters are reduced
        Nb_red["N"] = N11
        Nb_red["b"] = b1
        lTPl_red = csess.lTPl

        ## save reduced data
        with open(common.OUT_PATH / out_path / "CACHE_cred" / sess, "wb") as new_file:
            pickle.dump(Nb_red, new_file)
        del Nb_red
    else:
        # check est/red/fix
        tmp = N.index.difference(index_est.union(index_red).union(index_fix))
        if len(tmp) != 0:
            LOG.error(
                common.ERROR_COLOR[0]
                + "_reduction_per_session: Number of estimated/reduced/fixed parameter does not add up correctly! Parameters ("
                + ",".join(set(tmp.get_level_values("Type")))
                + ") might be fixed to their a priori value unintentionally! Process stops!"
                + common.ERROR_COLOR[1]
            )
            exit()

        ## check condition number of N22
        check_cond = 0  # performance of np.linalg.cond() is bad
        if check_cond:
            if np.linalg.cond(N22) > 1e16:  # threshold [Angermann et al. (2004)]
                LOG.warning(
                    common.WARNING_COLOR[0]
                    + "\tN22 of session "
                    + sess
                    + " is close to singular or badly scaled!"
                    + common.WARNING_COLOR[1]
                )

        ## constrain reduced stations/sources in N22
        if (
            red_formal_errors["station_reduce_formal_error"] != 0
            or red_formal_errors["source_reduce_formal_error"] != 0
        ):
            from .applyCONS import constraint_matrix_4_reduced_STASOU

            if red_formal_errors["station_reduce_formal_error"] != 0:
                HTPH, h, flag_red = constraint_matrix_4_reduced_STASOU(
                    "TRF",
                    N22,
                    red_formal_errors["station_reduce_formal_error"],
                )

                if HTPH is not None:
                    if current_number_of_session == 1:
                        LOG.warning(
                            common.WARNING_COLOR[0]
                            + "\tReduced stations are constrained with a formal error of "
                            + str(red_formal_errors["station_reduce_formal_error"])
                            + " cm!"
                            + common.WARNING_COLOR[1]
                        )
                    N22.loc[flag_red, flag_red] = N22.loc[flag_red, flag_red].add(HTPH)
                    b2.loc[flag_red] = b2.loc[flag_red].add(h)

            if red_formal_errors["source_reduce_formal_error"] != 0:
                HTPH, h, flag_red = constraint_matrix_4_reduced_STASOU(
                    "CRF", N22, red_formal_errors["source_reduce_formal_error"]
                )

                if HTPH is not None:
                    if current_number_of_session == 1:
                        LOG.info(
                            common.WARNING_COLOR[0]
                            + "\tReduced sources are constrained with a formal error of "
                            + str(red_formal_errors["station_reduce_formal_error"])
                            + " mas!"
                            + common.WARNING_COLOR[1]
                        )
                    N22.loc[flag_red, flag_red] = N22.loc[flag_red, flag_red].add(HTPH)
                    b2.loc[flag_red] = b2.loc[flag_red].add(h)

        ## reduce N11
        try:  # check for singularity of N22 (session is removed)
            invN22 = pd.DataFrame(np.linalg.inv(N22.values), N22.columns, N22.index)
        except np.linalg.LinAlgError:
            return sess, 0.0, 0, 0
        N12 = N_filter_est_0.loc[:, index_red_in_N]
        N21 = N12.transpose()
        Nb_red["N"] = N11.subtract(N12.dot(invN22).dot(N21))
        Nb_red["b"] = b1.subtract(N12.dot(invN22).dot(b2))
        lTPl_red = csess.lTPl - b2.dot(invN22).dot(b2)

        ## save reduced data (for combination)
        with open(common.OUT_PATH / out_path / "CACHE_cred" / sess, "wb") as new_file:
            pickle.dump(Nb_red, new_file)
        del Nb_red

        ## save information for backward solution
        if flag_BWS:
            # save session-wise N22, N21 and b2 for backward solution
            bws_sol = BACKWARD(
                N11, N12, invN22, b1, b2, csess.lTPl, csess.info.vTPv, csess.x0
            )

            # save data for backward solution
            with open(
                common.OUT_PATH / out_path / "CACHE_bred" / sess, "wb"
            ) as new_file:
                pickle.dump(bws_sol, new_file)
            del bws_sol

        del N11, b1, N22, invN22, N12, N21, b2, b, N

    return (
        sess,
        lTPl_red,
        number_reduced_parameters,
        number_fixed_parameters,
    )
