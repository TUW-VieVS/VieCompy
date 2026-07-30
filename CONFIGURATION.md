# Description of configuration files of VieCompy
VieCompy can be run using either configuration files (parameter.txt and path.txt) and executing the main.py script or by
launching the graphical user interface (GUI, run start_gui.py). Note that the GUI also writes the current settings back to 
text files.

In the following, the configuration files are described (see also FUNCTIONS/common.py):

## parameter.txt 
Contains the parameter which can be set for the global solution, backward solution or single-session solution. See also common.py.
[0/1] usually refers to [no/yes - not apply/apply], if not stated differently. If a value is needed [value] is written.

	- perform_a_priori_transformations ... [0/1] a priori transformation is not performed/performed (coupled with parameterSINEX.py)
	- vlbi ... [0/1] input files are based on VLBI observations 
	- slr ... [0/1] input files are based on SLR observations - not fully implemented
	- local_ties ... [0/1] apply local ties [no/yes] - not fully implemented
	- parameter: ... [0/1/2] fix/estimate/reduce parameter*
		-- STAXYZ ... station coordinates [m]
		-- VELXYZ ... station velocities [m/yr]
		-- SOURADE ... source positions [rad]
		-- VELRADE ... source velocities [rad/yr]
		-- STAAR ... station seasonal harmonic amplitude (radial) [m]
		-- STAAE ... station seasonal harmonic amplitude (east) [m]
		-- STAAN ... station seasonal harmonic amplitude (north) [m]
		-- EOP ... Earth Orientation Parameter** 
		-- XPO ... polar motion x-direction [mas]
		-- YPO ... polar motion y-direction [mas]
		-- UT ... UT1-UTC [ms]
		-- NUT_X ... nutation correction X [mas]
		-- NUT_Y ... nutation correction Y [mas]
		-- TROTOT ... total (wet + dry) tropospheric delay [m]
		-- TGNTOT ... tropospheric gradient (north) [m]
		-- TGETOT ... tropospheric gradient (east) [m]
		-- ORB_OSC ... orbit parameter (osculating elements)**
		-- ORBSMA ... semi-major axis [m]
		-- ORBECC ... eccentricity [-] (can be transformed to [m])
		-- ORBINC ... inclination [mas]
		-- ORBRAN ... right ascension of the ascending node [mas]
		-- ORBAOP ... argument of perigee [mas]
		-- ORBAOL ... argument of latitude [mas]
		-- ORB_DYN ... orbit parameter (solar radiation pressure, dynamical parameter)**
		-- ORB_D0 ... solar radiation pressure D0 [nm/s2]
		-- ORB_Y0 ... solar radiation pressure Y0 [nm/s2]
		-- ORB_B0 ... solar radiation pressure B0 [nm/s2]
		-- ORB_DC ... solar radiation pressure DC [nm/s2]
		-- ORB_YC ... solar radiation pressure YC [nm/s2]
		-- ORB_BC ... solar radiation pressure BC [nm/s2]
		-- ORB_DS ... solar radiation pressure DS [nm/s2]
		-- ORB_YS ... solar radiation pressure YS [nm/s2]
		-- ORB_BS ... solar radiation pressure BS [nm/s2]
	- soft constraints ... [value]
		-- cons_TROTOT_rel_cm ... relative constraint for total tropospheric delay [cm]
		-- cons_TROTOT_abs_cm ... absolute constraint for total tropospheric delay [cm]
		-- cons_TGETOT_rel_cm ... relative constraint for tropospheric gradient (east) [cm]
		-- cons_TGETOT_abs_cm ... absolute constraint for tropospheric gradient (east) [cm]
		-- cons_TGNTOT_rel_cm ... relative constraint for tropospheric gradient (north) [cm]
		-- cons_TGNTOT_abs_cm ... absolute constraint for tropospheric gradient (north) [cm]
		-- cons_XPO_rel_mas ... relative constraint XPO [mas]                
		-- cons_YPO_rel_mas ... relative constraint YPO [mas]
		-- cons_UT_rel_mas ... relative constraint UT [mas]
		-- cons_NUT_X_rel_mas ... relative constraint NUT_X [mas]
		-- cons_NUT_Y_rel_mas ... relative constraint NUT_Y [mas]
	- datum constraints
		-- vlbi_datum_TRF_NNT ... [0/1] No-Net-Translation TRF 
		-- vlbi_datum_TRF_NNR ... [0/1] No-Net-Rotation TRF 
		-- vlbi_datum_TRF_NNS ... [0/1] No-Net-Scale TRF 
		-- vlbi_datum_CRF_NNR ... [0/1] No-Net-Rotation CRF 
		-- vlbi_datum_CRF_dz ... [0/1] dz (translation in declination)
		-- datum_method ... ["Helmert Rendering", "Constraints with Covariances (H)", "Constraints with Covariances (B)"] method of applying geodetic datum (see Kern (2025))
		-- datum_TRF_formal_error ... [value] introduce a formal error [mm] (only valid when selecting "Constraints with Covariances (H)" or "Constraints with Covariances (B)")
		-- datum_TRF_scaling_translation ... ["None", "sqrtN"] introduce scaling of NNT TRF based on the square root of number of stations or None
		-- datum_TRF_scaling_rotation ... ["RE_const", "RE_calc", "None"] introduce scaling of NNR TRF based on Earth radius (constant, derived from network) or None
		-- datum_CRF_scaling_rotation ... ["None"]
	- additional settings for station/source coordinate estimation
		-- station_reverse_calibration_loading ... [0/1] use correction term for b-vector in SINEX file (NORMAL_CALIBRATION LOADING_EFFECT) to reverse loading effects from NEQ
		-- station_reduce_externalNTLcorrectionsATM ... [0/1] reapply NTL corrections (atmosphere) (input is defined in path.txt - path_station_ntlcorr)					        station_reduce_externalNTLcorrectionsHYD ... [0/1] reapply NTL corrections (hydrology) (see above) 
		-- station_reduce_externalNTLcorrectionsOCN ... [0/1] reapply NTL corrections (oceanic) (see above) 
		-- station_fixEOP_network_size ... [0/value] fix EOPs for sessions with fewer than #value stations
		-- station_estSTA_criteria ... [number of sessions, years] criteria for global estimation of station coordinates (typically [15, 5], do not apply: [0,0])
		-- station_reference_epoch ... [value] reference epoch [year] 
		-- station_add_additionalbreaks ... [0/1] introduce additional discontinuity breaks (input is defined in path.txt - vlbi_path_station_additional_breaks)
		-- station_add_constant_velocity_constraints ... [0/1] introduce ties between intervals of selected stations to allow constant velocity (input is defined in path.txt - vlbi_path_station_constant_velocity)
		-- station_add_velocity_ties_constraints ... [0/1] introduce ties between different stations to allow constant velocity (input is defined in path.txt - vlbi_path_station_constant_velocity)
		-- station_reduce_selection ... [0/1] allow reduction of selected stations (input is defined in path.txt - vlbi_path_station_reduce)
		-- station_reduce_formal_error ... [value] introduce formal error between reduced/session-wise estimated station coordinates [cm]
		-- source_reduce_selection ... [0/1] allow reduction of selected sources (input is defined in path.txt - vlbi_path_source_reduce)
		-- source_reduce_formal_error ... [value] introduce formal error between reduced/session-wise estimated source coordinates [mas]
		-- source_fix_selection ... [0/1] allow fixing of selected sources (input is defined in path.txt - vlbi_path_source_fix)
	- settings for solution and output
		-- maxRMS ... [value] introduce maximal RMS for inclusion in global solution (do not apply: 9e99)
		-- out_plot ... [0/1] generate plots
		-- out_catalog ... [0/1] generate catalogs (station/source catalogs)
		# backward solution
		-- est_backward_solution ... [0/1] perform backward solution (only possible in combination with global solution)
		-- out_backward_solution_trf ... [0/1] generate reduced station coordinate output (bws_X.txt)
		-- out_backward_solution_eop ... [0/1] generate reduced EOP output (bws_X.txt)
		-- out_backward_solution_tropo ... [0/1] generate reduced troposphere output (bws_X.txt)
		# single-session solution 
		-- est_singlesession_solution ... [0/1] perform single-session solution (not in combination with backward solution, all parameters can either be session-wise estimated (status: reduced) or fixed)
		-- singlesession_solution_trf_datum_mode ... ["all", "TRF"] use either all stations or solely stations included in a priori TRF for datum
		-- singlesession_solution_crf_datum_mode ... ["all", "TRF"] use either all sources or solely sources included in a priori CRF for datum
		-- out_singlesession_solution_trf ... [0/1] generate station coordinate output (sw_X.txt)
		-- out_singlesession_solution_eop ... [0/1] generate EOP output (sw_X.txt)
		-- out_singlesession_solution_tropo ... [0/1] generate troposphere output (sw_X.txt)
	- additional settings (VLBI observations to satellite)
		-- vlbi_satellite ... ["separate", "combined"] estimate station coordinates separately (from quasar and satellite) or combine observations
		-- vlbi_satellite_datum_TRF_NNT ... [0/1] No-Net-Translation TRF (if separate, else take vlbi_datum_TRF_X setting)
		-- vlbi_satellite_datum_TRF_NNR ... [0/1] No-Net-Rotation TRF (see above)
		-- vlbi_satellite_datum_TRF_NNS ... [0/1] No-Net-Scale TRF (see above)
		-- vlbi_satellite_station_add_velocity_ties_constraints ... [0/1] introduce velocity ties between estimated from satellite

## path.txt 
Contains the paths to files used for the global solution, backward solution or single-session solution.

	- input/output files
		-- vlbi_path_in ... path to VLBI SINEX folder
		-- vlbi_parameterSINEX_type ... parameter type for input providing more information on a priori parameterization of SINEX files (coupled with parameterSINEX.py)
		-- slr_path_in ... path to SLR SINEX folder - not fully implemented yet
		-- path_out ... output path (DATA/OUT/...)
	- additional files
		-- path_station_ntlcorr ... path to NTL corrections (supports ESMGFZ and DGFI input) 
		-- path_station_localties ... path to file with local ties (e.g., ITRF2020-TIE-SNX) - not fully implemented yet
		# VLBI
		-- vlbi_path_station_codes ... path to station codes (ns-codes.txt)
		-- vlbi_path_station_datum ... path to text file with list of datum stations (see example.txt) 
		-- vlbi_path_station_reduce ... path to text file with list of to-be reduced stations (see example.txt) (coupled with parameter.txt - station_reduce_selection)
		-- vlbi_path_station_additional_breaks ... path to text file with list of additional discontinuity breaks (sinex format, see VLBI_discont_itrf2020.txt) (coupled with parameter.txt - station_add_additionalbreaks)
		-- vlbi_path_station_constant_velocity ... path to text file with list of stations (and intervals) which should have constant velocity (see example.txt) (coupled with parameter.txt - station_add_constant_velocity_constraints)
		-- vlbi_path_station_velocity_ties ... path to text file with list of stations for which ties should be introduced (see example.txt) (coupled with parameter.txt - station_add_velocity_ties_constraints)
		-- vlbi_path_station_seasvar ... path to text file for which seasonal variations should be estimated (see example.txt) (coupled with parameter.txt - STAAN, STAAE, STAAR)
		-- vlbi_path_source_datum ... path to tets file with list of datum sources (see icrf3sx_defining_IERS_all303.txt)
		-- vlbi_path_source_reduce ... path to text file with list of to-be reduced sources (see special_handling_39.txt) (coupled with parameter.txt - source_reduce_selection)
		-- vlbi_path_source_fix ... path to text file with list of to-be fixed sources (see example.txt) (coupled with parameter.txt - source_fix_selection)
		# SLR - not fully implemented yet
		-- slr_path_station_codes ... path to station codes (ITRF2020-u2023_SLR.SSC.txt)
		-- slr_path_station_datum
		-- slr_path_station_reduce
		-- slr_path_station_additional_breaks
		-- slr_path_station_velcons
		-- slr_path_station_velties
		-- slr_path_station_seasvar

## parameterSINEX.py
The file can be used to define additional information on models and parameterization used in input SINEX files, which is not sufficiently provided in the file itself. In VIE solutions, the header is read and the
information is extracted directly from it. However, for others, this is not possible.

	- Parameter and currently implemented models:
		-- TRF                  a priori TRF reference frame [itrf2014, itrf2020, itrf2020_u2023, dtrf2020, vievstrf***]
		-- CRF                  a priori CRF reference frame (ICRF or VieVS formatted files and IVS_ScrNamesTable)
		-- EOP                  a priori EOP time series [C04_20_1962_now, ] (NA for information not available/not known)
		-- EOP_parameterization a priori EOP parameterization ["PWLO", "OR"] (piecewise linear offsets, offset+rate)
		-- tidal_UT_variations  [UT1R, UT1S]
		-- ocean_tides          [IERS Desai Sibois, IERS Conventions 2003]
		-- libration_UT         [IERS Conventions 2010]
		-- libration_PM         [IERS Conventions 2010]

Based on this, a "target" and "current" (or another name, to-be entered in path.txt - vlbi_parameterSINEX_type) parameterization can be defined.
If parameter.txt - perform_a_priori_transformations is activated, an a priori EOP transformation might be triggered if "current" and "target" to not match in the following settings:
(When working with VIE SINEX files, you do not have to define the current parameterization, since the header provides all necessary information. This is more relevant for other SINEX files.)
		-- EOP
		-- parameterization 

## Additional settings available in the source code 
Help: search in respective file for "MANUAL SETTING"
- write a SINEX file (after a priori transformation): FUNTIONS/read.py - readSNX ("write_sinex_and_exit")
- add new a priori reference frame: FUNTIONS/read.py - read_a_priori_TRF or read_a_priori_CRF ("name2file", add reading function)
- change/update backup reference frame: FUNTIONS/read.py - read_a_priori_TRF ("name2file", replace file for "vievstrf")
- when transforming from offset and rate to PWLO - select EOP interval [24h, 48h]: FUNTIONS/read.py - readSNX ("EOP_interval_for_PWLO")

# VieCompy Performance
To achieve maximum performance, please ensure that your IDE/VM and numerical backend settings are configured appropriately. E.g., for PyCharm, adjust vmoptions under
Help -> Edit Custom VM Options ...

__________________________________________________________
* "Fix" refers to fix to a priori value, "estimate" refers to globally estimate and "reduce" refers to session-wise estimate parameters.
** Global parameters (EOP, ORB_OSC, ORB_DYN,...) override the individual settings for all parameters within that group (e.g., EOP = XPO, 
YPO, UT1, NUT_DX, and NUT_DY). If different parameterizations are required for individual components, do not define the global parameter;
instead, comment it out and specify each component separately.
*** Attention! When selecting vievstrf, a hard-coded file version is used, check function FUNCTIONS/read.read_a_priori_TRF)





