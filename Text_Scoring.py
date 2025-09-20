# Provides tools to score pre-processed plain text.
import regex
import re
import xml.etree.ElementTree as ET
import calendar

leg_hist_reports_list = ["conference report", "conf. rep.", "conf. rpt.", "conf.rep.", "conf.rpt.", "conf. rept.", "conf.rept.",\
                         "house report", "h. rep.", "h.rep.", "h. rpt.", "h.rpt."
                         "h.r. rep.", "h. r. rep.", "h.r. rpt.", "h. r. rpt.", "h.r.rep.", "h.r.rpt.", \
                         "h. rept.", "h.rept.", "h. r. rept.", "h.r.rept.", "h.r. rept.",\
                         "senate report", "s. rep.", "s. rpt.", "s.rep.", "s.rpt.", "s. rept.", "s.rept.",\
                         "comm. rep.", "comm.rep.", "comm. rpt.", "comm.rpt.", "comm. rept.", "comm.rept."]

leg_hist_hearings_list = ["congressional hearing", "cong. rec.", "cong.rec.", "committee hearing",
                          "senate hearing", "house hearing", "conference hearing", "congressional record", "rec. doc."]

leg_hist_misc_list = ["legislative history", "h. subcomm.", "s. subcomm.", "history of the legislation", \
                      "house committee", "senate committee", "conference committee", \
                      "h.r. comm.", "h. r. subcomm.", "s. comm."]

leg_hist_list = leg_hist_reports_list + leg_hist_hearings_list + leg_hist_misc_list

linguistic_canon_list = ["expressio ", "expresio ", "inclusio ", "noscitur a sociis", \
                         "ejusdem generis", "last antecedent", "plain meaning"]

dictionary_list = ["dictionary", "dictionarium", "linguae britannicae", "world book", "funk & wagnalls"]

whole_act_list = ["whole act", "whole-act", "whole code", "whole-code", "in pari materia", "meaningful variation", "consistent usage"]

surplusage_list = ["surplusage", "superfluity", "superfluities"]

holistic_textual_list = surplusage_list + whole_act_list

textualist_list = linguistic_canon_list + dictionary_list + holistic_textual_list

normative_neutral_list = ["compliance burden", "financial burden", "administrative burden", "regulatory burden", \
                          "compliance cost", "good public policy", "public policy goal", \
                          "efficient administration", "efficient enforcement", \
                          "public policy grounds", "burdensome", "clarity"]

normative_pro_taxpayer_list = ["fairness", "intrusive", "unjust", "unfair"]

normative_list = normative_neutral_list + normative_pro_taxpayer_list

sub_over_form_list = ["substance over form", "substance-over-form"]

econ_substance_list = ["economic substance", "economic-substance", "sham transaction", "sham-transaction",
                       "business purpose doctrine", "business-purpose doctrine"]

ass_income_list = ["assignment of income", "assignment-of-income"]

step_trans_list = ["step transaction", "step-transaction"]

tax_canon_list_of_lists = [sub_over_form_list, econ_substance_list, ass_income_list, step_trans_list]

tax_sub_canons_list = sub_over_form_list + econ_substance_list + ass_income_list + step_trans_list

general_sub_canons_list = ["charming betsy", "rule of lenity", "absurd result", "implied repeal",
                           "implicit repeal", "implicitly repeal", "repeal by implication", "presumption against preemption",
                           "presumption against pre-emption", "avoidance canon", "canon of avoidance",
                           "constitutional avoidance"]

deference_canons_list = ["chevron", "auer", "seminole rock", "skidmore"]

jurisdiction_list = ["subject-matter jurisdiction", "subject matter jurisdiction",
                     "diversity jurisdiction", "federal-question jurisdiction", "federal question jurisdiction"]

# Consider adding "purpose", "meaning", "intent", "intend" to part_2, , "usc", "pub l no", and moving around "congress", "usc", "pub l no"
statutory_list_part_1 = ["statute", "statutory", "legislation", "code", "section", "congress", "usc", "pub l no"]
statutory_list_part_2 = ["interpret", "construe", "construing", "construction", "read"]
statutory_list_supplementary_alone = []
statutory_list = statutory_list_part_1 + statutory_list_part_2 + statutory_list_supplementary_alone

statutory_alone_list = ["statute", "statutory", "legislation", "congress", "usc", "pub l no", "internal revenue code", "the code"]

commenter_list = ["commenter", "commentor", "commentator"]
# Experimenting with a more capacious term set
# commenter_list = ["comment"]

all_sub_canons_list = tax_sub_canons_list + general_sub_canons_list + deference_canons_list

leg_text_list = leg_hist_list + textualist_list
all_list = leg_hist_list + textualist_list + normative_list + all_sub_canons_list + statutory_list + jurisdiction_list
all_but_substantive_canons_list = leg_hist_list + textualist_list + normative_list + statutory_list + jurisdiction_list
faithful_agent_list = leg_hist_list + textualist_list + general_sub_canons_list + deference_canons_list

# Returns a list of strings containing all *words* (not just *strings*) used for analysis in this program
def get_all_analyzed_strings():

	all_analyzed_strings = []

	for string in all_list:
		all_analyzed_strings = all_analyzed_strings + string.split()

	return all_analyzed_strings

# Calculates total word count of document.
def document_word_count(plain_text):
	return (len(plain_text.split()))

def leg_hist_tf(plain_text):
	return leg_hist_count(plain_text) / len(plain_text)

# Investigates the use of legislative history by identifying which terms are the most popular
def investigate_term_use(plain_text, list):
	total = 0
	for term in list:
		count = plain_text.count(term)
		total = total + count
		if count > 0:
			print ("Occurrences of " + term + ": " + str(count))
	print("Total: " + str(total))

# Calculates the number of legislative history terms within a particular document.
def leg_hist_count(plain_text):

	hit_count = 0

	# To avoid false positives, remove instances of "pers. comm" (similar to "s. comm." but refers to "personal
	# communcations")
	plain_text = plain_text.replace("pers. comm.", "")

	# Add every occurrence of a term related to legislative history
	for leg_hist_term in leg_hist_list:
		hit_count = hit_count + plain_text.count(leg_hist_term)

	return hit_count

# If document contains ANY legislative history terms, returns the document's word count.
# (This is so that the denominator doesn't have to change versus the word count metrics.)
def leg_hist_yes(plain_text):

	# To avoid false positives, remove instances of "pers. comm" (similar to "s. comm." but refers to "personal
	# communcations")
	plain_text = plain_text.replace("pers. comm.", "")

	for leg_hist_term in leg_hist_list:

		if leg_hist_term in plain_text:
			return 1

	return 0

# Calculates the number of legislative history terms within a particular document, using regex for fuzzy matching.
def leg_hist_count_fuzzy(plain_text):

	tf_count = 0

	# Add every occurrence of a term related to legislative history
	tf_count = tf_count + len(regex.findall(r"(legislative history){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(h\.r\. conf\. rep\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(house report){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(conference report){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(h\.r\. rep\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(senate report){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(s\. rep\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(conf\. rep\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(h\. subcomm\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(s\. subcomm\.){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(congressional record){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(congressional hearing){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(history of the legislation){e<=1}", plain_text))

	return tf_count

# Calculates the number of baseline common terms in a particular document.
def common_term_count(text):
	hit_count = 0

	text = text.replace(".", " ")
	list_of_words = text.split()

	for word in list_of_words:
		if word == "the" or word == "of" or word == "and":
			hit_count = hit_count + 1

	return hit_count

# Calculates the number of textualist terms within a particular document.
def textualist_count(plain_text):
	hit_count = 0

	# Remove references to "dictionary act"
	if "dictionary act" in plain_text:
		plain_text = plain_text.replace("dictionary act", "")

	# Add every occurrence of a term related to textualism
	for textualist_term in textualist_list:
		hit_count = hit_count + plain_text.count(textualist_term)

	return hit_count

def textualist_yes(plain_text):

	# Remove references to "dictionary act"
	if "dictionary act" in plain_text:
		plain_text = plain_text.replace("dictionary act", "")

	for textualist_term in textualist_list:
		if textualist_term in plain_text:
			return 1

	return 0

# Calculates the number of substantive tax canons within a particular document.
def substantive_canon_count(plain_text):
	hit_count = 0

	# Add every occurrence of a substantive canon
	for canon in tax_sub_canons_list:
		hit_count = hit_count + plain_text.count(canon)

	return hit_count

# Calculates the number of textualist terms within a particular document, using regex for fuzzy matching.
def textualist_count_fuzzy(plain_text):

	tf_count = 0

	# Add every occurrence of a term related to textualism

	# Linguistic canons
	tf_count = tf_count + len(regex.findall(r"(expressio unius){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(noscitur a sociis){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(ejusdem generis){e<=1}", plain_text))
	tf_count = tf_count + len(regex.findall(r"(last antecedent){e<=1}", plain_text))

	return tf_count

def string_contains_faithful_agency(plain_text):

	for fa_string in faithful_agent_list:
		if fa_string in plain_text:
			return True

	return False

def normative_count(plain_text):

	hit_count = 0

	# Remove erroneous matches
	plain_text = plain_text.replace("treasury inspector general for tax administration", "")
	# Refers to a specific line on an IRS form
	plain_text = plain_text.replace("effective tax administration", "")

	# In order to avoid statutory interpretation, remove all sentences containing "faithful agency"
	# (i.e., legislative history or textualist terms).
	plain_text = ".".join([sentence for sentence in plain_text.split('.') if not string_contains_faithful_agency(sentence)])

	# if "burden" in plain_text:
	#     plain_text = plain_text.replace("recordkeeping burden", "")
	#     plain_text = plain_text.replace("reporting burden", "")
	#     plain_text = plain_text.replace("burden on form", "")
	#     plain_text = plain_text.replace("burden for form", "")
	#     plain_text = plain_text.replace("annual burden", "")
	#     plain_text = plain_text.replace("paperwork burden", "")
	#     plain_text = plain_text.replace("burdens of ownership", "")
	#     plain_text = plain_text.replace("burden of ownership", "")
	#     plain_text = plain_text.replace("burden of pro", "")

	# Add every occurrence of a normative term
	for normative_term in normative_neutral_list:
		hit_count = hit_count + plain_text.count(normative_term)

	return hit_count + normative_pro_taxpayer_count(plain_text)


def commenter_yes(plain_text):

	for word in commenter_list:
		if word in plain_text:
			return 1

	return 0


def commenter_count(plain_text):

	count = 0

	for word in commenter_list:
		count = count + plain_text.count(word)

	return count


def normative_yes(plain_text):

	# Remove erroneous matches
	plain_text = plain_text.replace("treasury inspector general for tax administration", "")
	# Refers to a specific line on an IRS form
	plain_text = plain_text.replace("effective tax administration", "")

	# In order to avoid statutory interpretation, remove all sentences containing "faithful agency"
	# (i.e., legislative history or textualist terms).
	plain_text = ".".join([sentence for sentence in plain_text.split('.') if not string_contains_faithful_agency(sentence)])

	for normative_term in normative_neutral_list:

		if normative_term in plain_text:

			return 1

	return 0

def normative_pro_taxpayer_count(plain_text):

	hit_count = 0

	# Remove erroneous matches
	if "fairness" in plain_text:
		plain_text = plain_text.replace("small business regulatory enforcement fairness act", "")

	# Add every occurrence of a normative pro-taxpayer term
	for pro_taxpayer_term in normative_pro_taxpayer_list:
		hit_count = hit_count + plain_text.count(pro_taxpayer_term)

	return hit_count

# Returns number of sentences within plain_text including an item from must_have_list_1 AND must_have_list_2
def within_sentence_count(plain_text, must_have_list_1, must_have_list_2):

	count = 0

	plain_text = plain_text.replace("\n", ".")
	sentences = plain_text.split(".")
	for sentence in sentences:

		# To avoid false positives, skip sentences that refer to sections of other documents (specifically executive
		# orders).
		if "executive order" in sentence and "section" in sentence:
			continue

		sentence_contains = False

		for must_have_1 in must_have_list_1:
			if must_have_1 in sentence:
				for must_have_2 in must_have_list_2:
					if must_have_2 in sentence:

						sentence_contains = True

		if sentence_contains:
			# print(sentence)
			count = count + 1

	return count

# This version of the statutory count uses "singletons", i.e. it doesn't require BOTH a statutory term AND
# an interpretive term.

def statutory_count_singletons(plain_text):

	# Need to pre-process so that the periods in "U.S.C." and "Pub. L. No." aren't considered sentence ends.
	plain_text = plain_text.replace("u.s.c.", "usc")
	plain_text = plain_text.replace("pub. l. no.", "pub l no")

	# currently modifying in code to use a broader definition for "statutory"

	statutory_count = 0

	# To avoid false positives, skip sentences discussing state law (presumed if word "state" is used)
	# Also skip references to Administrative Procedure Act and Regulatory Flexibility Act

	plain_text = plain_text.replace("\n", ".")
	sentences = plain_text.split(".")
	for sentence in sentences:
		if "state" in sentence:
			continue
		if "administrative procedure act" in sentence:
			sentence = sentence.replace("usc", "")
		if "regulatory flexibility act" in sentence:
			sentence = sentence.replace("usc", "")
		#if "erisa" in sentence or "affordable care act" in sentence:
		#	sentence = sentence.replace("the code", "")

		for statutory_term in statutory_alone_list:
			statutory_count = statutory_count + sentence.count(statutory_term)

	return statutory_count

# This is a combination of two-string searches and single-string search
def statutory_count(plain_text):

	# First, single-string:
	singleton_count = 0
	for substring in statutory_list_supplementary_alone:
		singleton_count = singleton_count + plain_text.count(substring)
		plain_text = plain_text.replace(substring, "")

	return within_sentence_count(plain_text, statutory_list_part_1, statutory_list_part_2)

def statutory_yes(plain_text):

	if statutory_count(plain_text) > 0:
		return 1
	else:
		return 0

class Tf_counter:

	hit_list: []

	def __init__(self, hit_list=None):
		self.hit_list = hit_list

	def tf_list_count (self, text=""):

		count = 0

		for term in self.hit_list:
			count = count + text.count(term)

		return count

# Given a block of text, returns all of the text after the first occurrence of a phrase indicating the start of
# and administrative/procedural section.
def get_first_occurrence_of_admin(plain_text, year):

	admin_phrase_list = ["administrative, procedural, and miscellaneous", \
	                     "administrative, procedural and miscellaneous", \
	                     "administrative and miscellaneous matters"]

	min_index = 10000000000
	min_phrase = None
	for phrase in admin_phrase_list:

		index = plain_text.find(phrase)
		if index != -1 and index < min_index:
			min_index = index
			min_phrase = phrase

	if min_phrase:

		split_list = plain_text.split(min_phrase)
		print(str(year) + " has phrase: " + min_phrase)
		return min_phrase.join(split_list[1:])

	return ""

def is_leg_phrase_in_text(plain_text, leg_phrase_list):

	for phrase in leg_phrase_list:

		if phrase in plain_text:
			return True

	return False


# Pre-process Fed Reg preambles.
def pre_process_fed_reg(text):

	# Remove proper nouns, simplistically by removing capitalized words other than at the beginning of sentences.
	# text = re.sub(r'([^.])( [A-Z]\w*)', r'\1', text)

	# Make the plain text entirely lowercase.
	text = text.lower()

	# Replace special characters with whitespace
	text = re.sub('[^a-zA-Z0-9 \.]', '', text)

	# Replace all whitespace with single spaces (to avoid problems with line breaks and multiple spaces).
	text = " ".join(text.split())

	return text

def td_count(text):

	count = 0

	td_list = [m.start() for m in re.finditer('t\.d\.', text)]
	td_list = td_list + [m.start() for m in re.finditer('t\. d\.', text)]

	for index in td_list:

		substring_to_check = text[index:index + 200]

		no_matches = True

		if "amended" in substring_to_check:
			no_matches = False

		if "modified" in substring_to_check:
			no_matches = False

		if "action" in substring_to_check:
			no_matches = False

		if no_matches:
			continue

		substring = text[index + 5:]
		end = substring.find("approved")
		if end == -1:
			end = 9999999

		alt_end_list = ["secretary of the treasury", "commissioner of internal revenue", "filed", "january",
		                "february", "march", "april", "june", "july", "august", "september", "october",
		                "november", "december", "t.d.", "t. d."]

		for alt_end in alt_end_list:

			alt_end_loc = substring.find(alt_end)

			if alt_end_loc < end and alt_end_loc != -1:
				end = alt_end_loc

		if end == 9999999:
			end = 0

		td_text = substring[:end]

		if len(td_text) > 50000:
			print(td_text)

		count = count + len(td_text.split())

	return count




# Used in the following function, all AUTH phrases that indicate interpretative
interpretative_reg_list = ["26 U.S.C. 7805 * * *", "26 U.S.C. 7805.", "26 U.S.C. 7805. * * *", "26 U.S.C. 7805  * * *", \
                           "26 U.S.C. 7805 * * *.", "26 U.S.C. 7805 * * * *", "26 U.S.C. 7805.  * * *", "26 U.S.C. 7805* * *", \
                           "26 U.S.C. 7805 ***", "26 U.S.C. 7805 * * *", "26 U.S.C. 7805 *  *  *", "26 U.S.C. 7805", \
                           "26 U.S.C. 7805 * *  *", "26 U.S.C. 7805. * * *", "26 U.S.C. 7805 * * *", "26 U.S.C. 7805, * * *", \
                           "25 U.S.C. 7805 * * *", "26 U.S.C. 7805 * * *", "26 U.S.C.7805.", "26 U.S.C 7805 * * *", \
                           "26 U.S.C. 7805 * *  *", "26 U.S.C. 7805.* * *", "26 U.S.C. 7805  * * *.", "26 U.S.C. 7805 * * *.”", \
                           "26 U.S.C. 7805, unless otherwise noted."]

# Identify any regulation that is unambiguously interpretative (i.e., only cites 26 U.S.C. 7805 as authority)
# Takes as argument, ElementTree object representing RegText promulgated by IRS
def is_interpretative(regtext: ET):

	# This variable is true if ANY Auth object references something other than 7805
	some_auth_not_7805 = False

	# This variable is true if there is at least one AUTH object
	at_least_one_auth = False

	for auth in regtext.findall("AUTH"):

		at_least_one_auth = True
		auth_text = ""

		for paragraph in auth.findall("P"):
			if paragraph.text != None:
				auth_text = auth_text + paragraph.text

		matches_any_phrase_in_list = False
		for phrase in interpretative_reg_list:
			if auth_text.strip() == phrase:
				matches_any_phrase_in_list = True

		if matches_any_phrase_in_list == False:
			some_auth_not_7805 = True

	if some_auth_not_7805 == True or at_least_one_auth == False:
		return False
	else:
		return True




# Identify any regulation that is unambiguously legislative (i.e., does not cite 26 U.S.C. 7805 as authority)
# Takes as argument, ElementTree object representing RegText promulgated by IRS
def is_legislative(regtext: ET):

	# This variable is true if ANY Auth object references something other than 7805
	some_auth_7805 = False

	# This variable is true if there is at least one AUTH object
	at_least_one_auth = False

	for auth in regtext.findall("AUTH"):

		at_least_one_auth = True
		auth_text = ""

		for paragraph in auth.findall("P"):
			if paragraph.text != None:
				auth_text = auth_text + paragraph.text

		if "7805" in auth_text:
			some_auth_7805 = True

	if some_auth_7805 == True or at_least_one_auth == False:
		return False
	else:
		return True



# Returns true if REGTEXT contains at least one AUTH object, false otherwise.
def regtext_contains_some_auth(regtext: ET):

	contains_some_auth = False

	for auth in regtext.findall("AUTH"):

		contains_some_auth = True

	return contains_some_auth



# Takes as an argument an entire RULE-level XML object and returns True if every AUTH it contains is interpretative
# and it contains at least one AUTH object, False otherwise.
def is_entirely_interpretative(rule: ET):

	for supplemental_info in rule.findall('SUPLINF'):

		at_least_one_interpretative = False
		at_least_one_not_interpretative = False

		for regtext in supplemental_info.findall("REGTEXT"):

			if is_interpretative(regtext):
				at_least_one_interpretative = True
			elif regtext_contains_some_auth(regtext):
				at_least_one_not_interpretative = True

		if at_least_one_interpretative == False or at_least_one_not_interpretative == True:
			return False
		else:
			return True


# Takes as an argument an entire RULE-level XML object and returns True if every AUTH it contains is legislative
# and it contains at least one legislative AUTH object, False otherwise.
def is_entirely_legislative(rule: ET):
	for supplemental_info in rule.findall('SUPLINF'):

		at_least_one_legislative = False
		at_least_one_not_legislative = False

		for regtext in supplemental_info.findall("REGTEXT"):

			if is_legislative(regtext):
				at_least_one_legislative = True
			elif regtext_contains_some_auth(regtext):
				at_least_one_not_legislative = True

		if at_least_one_legislative == False or at_least_one_not_legislative == True:
			return False
		else:
			return True



# Takes as an argument an entire RULE-level XML object and returns length of the regulation it contains, as an int.
def get_reg_length(rule: ET):

	total_reg_length = 0

	for supplemental_info in rule.findall('SUPLINF'):

		for regtext in supplemental_info.findall("REGTEXT"):

			regtext_as_text = ET.tostring(regtext, method="text")
			total_reg_length = total_reg_length + document_word_count(regtext_as_text)

	return total_reg_length



# Tests whether a citation to authority contains the "three asterisks" indicating an amendment to a regulation may
# have specific statutory authority, even though only general authority is specifically cited.
def has_three_asterisks(rule: ET):

	at_least_one_three_asterisks = False

	for supplemental_info in rule.findall('SUPLINF'):

		for regtext in supplemental_info.findall("REGTEXT"):

			for auth in regtext.findall("AUTH"):

				auth_text = ""

				for paragraph in auth.findall("P"):
					if paragraph.text != None:
						auth_text = auth_text + paragraph.text

				if "*" in auth_text:
					# print(auth_text)
					auth_text = " ".join(auth_text.split())

					if "* * *" in auth_text:
						# print("It's all true!")
						at_least_one_three_asterisks = True

	return at_least_one_three_asterisks


def construct_citation(rule: ET, day: int, month: int, year: int, vol_str: str):
	month_str = calendar.month_name[month]
	date_str = month_str + " " + str(day) + ", " + str(year)
	# print("Date str: " + date_str)

	preamble = rule.find('PREAMB')

	# Fed Reg's XML schema is this weird nonsense where PRTPAGE tags are randomly interspersed whenever
	# the page is flipped. So need to use XPath to search all descendants to grab the page number.
	page_list = rule.findall(".//PRTPAGE")
	page_str = "N/A"
	if len(page_list) > 0:
		if page_list[0].get("P") != None:
			page_str = page_list[0].get("P")

	# print("Page str: " + page_str)

	cfr_xml = preamble.find('CFR')
	if cfr_xml != None:
		cfr_str = cfr_xml.text
	else:
		cfr_str = "N/A"
	# print("CFR str: " + cfr_str)
	subject_str = preamble.find('SUBJECT').text
	# print("Subject str: " + subject_str)

	# Construct citation
	# Example: Importation of Fruits and Vegetables, 60 Fed. Reg. 50,379 (Sept. 29, 1995) (to be codified at 7 C.F.R. pt. 300).
	citation_text = subject_str + ", " + vol_str + " Fed. Reg. " + page_str + " (" + date_str + ") (to be codified at " + cfr_str + ")."

	return citation_text
