* Set up log
log using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\log", text replace

* Install packages
* ssc install outreg2
* ssc install winsor

* Import data
import delimited "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\output_diff_stat.csv"

* Generate TF variables, scaled to be per million
gen stat_tf = (statutory_count / word_count) * 1000000
gen norm_tf = (normative_count / word_count) * 1000000
gen purp_tf = (purposivist_count / word_count) * 1000000
gen text_tf = (textualist_count / word_count) * 1000000
gen commenter_tf = (commenter_count / word_count) * 1000000
*gen log_commenter_tf = ln(commenter_tf + 1)
*gen log_norm_tf = ln(norm_tf + 1)
*gen log_stat_tf = ln(stat_tf + 1)
*gen log_commenter_count = ln(commenter_count + 1)
*gen log_word_count = ln(word_count + 1)

* Generate quadratic regulation_length and word_count variable
*gen reg_length_2 = reg_length ^ 2
*gen word_count_2 = word_count ^ 2

* Generate presidential administration dummy
gen dem_administration = 0
replace dem_administration = 1 if (year < 2001) | (year > 2009 & year < 2017)
replace dem_administration = 1 if (year == 2001 & month == 1 & day < 20)
replace dem_administration = 1 if (year == 2017 & month == 1 & day < 19)

* * * * * DESCRIPTIVE STATISTICS
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\descriptive_statistics.xls", sum(detail) keep(norm_tf stat_tf purp_tf word_count commenter_tf reg_length reading_level dem_administration) eqkeep(N mean p50 min max sd) replace 

* * * * * winsorized
winsor stat_tf, gen(stat_tf_winsor) p(0.025)
winsor norm_tf, gen(norm_tf_winsor) p(0.025)
winsor purp_tf, gen(purp_tf_winsor) p(0.025)
winsor text_tf, gen(text_tf_winsor) p(0.025)
winsor commenter_tf, gen(commenter_tf_winsor) p(0.025)
winsor commenter_count, gen(commenter_count_winsor) p(0.025)
winsor word_count, gen(word_count_winsor) p(0.025)

* Generate pre- / post-Mayo dummy
gen post_mayo = 0
replace post_mayo = 1 if (year > 2011) | (year == 2011 & month > 1) | (year == 2011 & month == 1 & day > 11)

* Generate post-Mayo time trend
gen year_post_mayo = year * post_mayo

* Generate interaction term
gen interpretative_post_mayo = is_interpretative * post_mayo

* Encode agency name as variable
encode agency, gen(agency_num)

* Generate mixed legislative / interpretative variable to drop
generate mixed_interp_leg = 0
replace mixed_interp_leg = 1 if tax_reg_dummy == 1 & is_interpretative == 0 & is_legislative == 0

* Now drop those observations from the regression
drop if mixed_interp_leg == 1

* Generate variables to exclude asterisks
gen interpretative_no_asterisks = 0
replace interpretative_no_asterisks = 1 if tax_reg_dummy == 1 & asterisks_dummy == 0
gen interp_no_ast_post_mayo = interpretative_no_asterisks * post_mayo
* gen exclude_for_asterisk_reg = 0
* replace exclude_for_asterisk_reg = 1 if tax_reg_dummy == 1 & interpretative_no_asterisks == 0

* Drop observations after 2017, to avoid bias from IRS changes
* drop if year > 2017

* Drop observations if reg_length <= 0 or if word_count < 50
* drop if reg_length <= 0 

gen high_reading_level = 0
replace high_reading_level = 1 if reading_level > 12

* * * * * Basic stats
*summ word_count if is_interpretative == 1 & post_mayo == 0 
*summ word_count if is_interpretative == 0 & post_mayo == 0
*summ word_count if is_interpretative == 1 & post_mayo == 1
*summ word_count if is_interpretative == 0 & post_mayo == 1

*summ commenter_tf if is_interpretative == 1 & post_mayo == 0 
*summ commenter_tf if is_interpretative == 0 & post_mayo == 0
*summ commenter_tf if is_interpretative == 1 & post_mayo == 1
*summ commenter_tf if is_interpretative == 0 & post_mayo == 1




* * * * * OLS REGRESSIONS
* Normative
reg norm_tf post_mayo is_interpretative interpretative_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", replace ctitle(OLS_basic_norm)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", replace ctitle(Normative)

reg norm_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_trend_norm)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Normative)

reg norm_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_controls_norm)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Normative)

* Statutory
reg stat_tf post_mayo is_interpretative interpretative_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_basic_statut)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Statutory)

reg stat_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_trend_statut)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Statutory)

reg stat_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_controls_statut)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Statutory)

* Preamble Length
reg word_count post_mayo is_interpretative interpretative_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_basic_pream)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(word_count)

reg word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_trend_pream)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(word_count)

reg word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_controls_pream)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(word_count)

* Commenter TF
reg commenter_tf post_mayo is_interpretative interpretative_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_basic_comment)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(Commenter)

reg commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_trend_comment)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(Commenter)

reg commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, cluster(agency_num)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_ols.xls", append ctitle(OLS_controls_comment)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table8.xls", append ctitle(Commenter)


* * * * * GENERAL IDENTIFICATION - NORMATIVE TERMS - INTERPRETATIVE VS ALL

* Two-part regressions
twopm norm_tf post_mayo is_interpretative interpretative_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", replace ctitle(2_part_basic)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", replace ctitle(Basic)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", append ctitle(2_part_average_basic)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", append ctitle(Basic Combined)

twopm norm_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", append ctitle(2_part_trend)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", append ctitle(Trend)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", append ctitle(2_part_average_trend)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", append ctitle(Trend Combined)

twopm norm_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", append ctitle(2_part_controls)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", append ctitle(Controls)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_normative_2_part.xls", append ctitle(2_part_average_controls)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table1.xls", replace ctitle(Normative)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table9.xls", append ctitle(Controls Combined)






* * * * * GENERAL IDENTIFICATION - STATUTORY TERMS - INTERPRETATIVE VS ALL

* Two-part regressions
twopm stat_tf post_mayo is_interpretative interpretative_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", replace ctitle(2_part_basic)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", append ctitle(2_part_average_basic)

twopm stat_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", append ctitle(2_part_trend)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", append ctitle(2_part_average_trend)

twopm stat_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", append ctitle(2_part_controls)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_stat_2_part.xls", append ctitle(2_part_average_controls)






* * * * * GENERAL IDENTIFICATION - PURPOSIVIST TERMS - INTERPRETATIVE VS ALL

* Two-part only
twopm purp_tf post_mayo is_interpretative interpretative_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", replace ctitle(2_part_basic)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", replace ctitle(Basic)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", append ctitle(2_part_average_basic)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Basic Combined)

twopm purp_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", append ctitle(2_part_trend)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Trend)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", append ctitle(2_part_average_trend)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Trend Combined)

twopm purp_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", append ctitle(2_part_controls)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Controls)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_purp_2_part.xls", append ctitle(2_part_average_controls)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table2.xls", replace ctitle(Legislative History)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table12.xls", append ctitle(Controls Combined)






* * * * * * * * * * GENERAL IDENTIFICATION - COMMENTER REFERENCES - INTERPRETATIVE VS ALL

* Basic
twopm commenter_tf post_mayo is_interpretative interpretative_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", replace ctitle(2_part_basic)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_average_basic)

* Time Trend
twopm commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_time)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_average_time)

* Full controls
twopm commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_controls)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_average_controls)


* Extrapolating pre-trends
gen year_interpretative = year * is_interpretative
reg commenter_tf year if is_interpretative == 1 & year < 2011
reg commenter_tf year if is_interpretative == 0 & year < 2011

* Results are that slope is -106.1467 for interp, -26.23446 for other
gen commenter_pre_trend = -106.1467
replace commenter_pre_trend = -26.23446 if is_interpretative == 1

gen commenter_slope_extrap = commenter_pre_trend * year

twopm commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration commenter_slope_extrap, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_controls)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_commenter_2_part.xls", append ctitle(2_part_average_controls)




* * * * * * * * * * REGRESSION FOR PREAMBLE LENGTH
glm word_count post_mayo is_interpretative interpretative_post_mayo, family(gamma) vce(cluster agency_num) link(log)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_word_count.xls", replace ctitle(basic)

glm word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo, family(gamma) vce(cluster agency_num) link(log)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_word_count.xls", append ctitle(time trend)

glm word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, family(gamma) vce(cluster agency_num) link(log)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_word_count.xls", append ctitle(full controls)

* Extrapolating pre-trends
reg word_count year if is_interpretative == 1 & year < 2011
reg word_count year if is_interpretative == 0 & year < 2011

* Results are that slope is -35.62056 for interp, 19.66707 for other
gen preamble_pre_trend = 19.66707
replace preamble_pre_trend = -35.62056 if is_interpretative == 1

gen preamble_slope_extrap = preamble_pre_trend * year


glm word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration preamble_slope_extrap, family(gamma) vce(cluster agency_num) link(log) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_word_count.xls", append ctitle(full controls w extrapolation)







* * * * * * * * * * SHORTENED WINDOW REGRESSIONS
* Normative
twopm norm_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration if year > 2005 & year < 2016, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", replace ctitle(Normative_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", replace ctitle(Normative)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(Normative_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table3.xls", replace ctitle(Normative)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", append ctitle(Normative Combined)

* Statutory
twopm stat_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration if year > 2005 & year < 2016, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(Statutory_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", append ctitle(Statutory)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(Statutory_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table3.xls", append ctitle(Statutory)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", append ctitle(Statutory Combined)

* Preamble length
glm word_count post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration if year > 2005 & year < 2016, family(gamma) vce(cluster agency_num) link(log) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(word_count)

* Commenter
twopm commenter_tf post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration if year > 2005 & year < 2016, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(Commenter_2_part)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", append ctitle(Statutory)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_small_window.xls", append ctitle(Commenter_2_part)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table3.xls", append ctitle(Statutory)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table13.xls", append ctitle(Statutory Combined)


* * * * * * * * * * WINSORIZED REGRESSIONS
* Normative
twopm norm_tf_winsor post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", replace ctitle(Normative_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", replace ctitle(Normative)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(Normative_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table4.xls", replace ctitle(Normative)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", append ctitle(Normative Combined)

* Statutory
twopm stat_tf_winsor post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(Statutory_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", append ctitle(Statutory)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(Statutory_2_part)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table4.xls", append ctitle(Statutory)
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", append ctitle(Statutory Combined)

* Preamble length
glm word_count_winsor post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, family(gamma) vce(cluster agency_num) link(log) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(word_count)

* Commenter
twopm commenter_tf_winsor post_mayo is_interpretative interpretative_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(Commenter_2_part)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", append ctitle(Statutory)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_winsorized.xls", append ctitle(Commenter_2_part)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table4.xls", append ctitle(Statutory)
*outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\table14.xls", append ctitle(Statutory Combined)




* * * * * * * * * * REGRESSIONS EXCLUDING THREE ASTERISKS
* Normative
twopm norm_tf post_mayo interpretative_no_asterisks interp_no_ast_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", replace ctitle(Normative_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(Normative_2_part)

* Statutory
twopm stat_tf post_mayo interpretative_no_asterisks interp_no_ast_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult 
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(Statutory_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(Statutory_2_part)

* Preamble Length
glm word_count post_mayo interpretative_no_asterisks interp_no_ast_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, family(gamma) vce(cluster agency_num) link(log) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(word_count)

* Commenter
twopm commenter_tf post_mayo interpretative_no_asterisks interp_no_ast_post_mayo year year_post_mayo reg_length high_reading_level dem_administration, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(Commenter_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_no_asterisks.xls", append ctitle(Commenter_2_part)









* * * * * * * * * * PLACEBO TESTS FOR PRE-TREND

*drop placebo_post_treatment
*drop placebo_treated
*drop year_post_placebo
*drop years_times_placebo

gen years_from_mayo = (year - 2011) + (month - 1) / 12 + (day - 11) / 365
gen placebo_post_treatment = 0
replace placebo_post_treatment = 1 if years_from_mayo > -5 & years_from_mayo < 0
gen placebo_treated = placebo_post_treatment * tax_reg_dummy
gen year_post_placebo = year * placebo_post_treatment
gen years_times_placebo = years_from_mayo * placebo_post_treatment


* Normative
twopm norm_tf placebo_post_treatment is_interpretative placebo_treated year year_post_placebo reg_length high_reading_level dem_administration if years_from_mayo < -0.5, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", replace ctitle(Normative_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(Normative_2_part)

* Statutory
twopm stat_tf placebo_post_treatment is_interpretative placebo_treated year year_post_placebo reg_length high_reading_level dem_administration if years_from_mayo < -0.5, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(Statutory_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(Statutory_2_part)

* Preamble length
glm word_count placebo_post_treatment is_interpretative placebo_treated year year_post_placebo reg_length high_reading_level dem_administration if years_from_mayo < -0.5, family(gamma) vce(cluster agency_num) link(log) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(word_count)

* Commenter
twopm commenter_tf placebo_post_treatment is_interpretative placebo_treated year year_post_placebo reg_length high_reading_level dem_administration if years_from_mayo < -0.5, firstpart(logit) secondpart(glm, family(gamma) link(log))) vce(cluster agency_num) difficult
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(Commenter_2_part)
margins, eydx(*) post
outreg2 using "C:\Users\thech\OneDrive - law.nyu.edu\How Does Chevron Shape Agency Rulemaking, An Empirical Study\Results - Fed Reg\Stata Output\results_placebo.xls", append ctitle(Commenter_2_part)




