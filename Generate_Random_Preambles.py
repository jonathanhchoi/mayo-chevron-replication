# Design notes: need to randomly select 120 preambles. Each preamble should include a certain kind of term:
# normative, statutory, or legislative history. 40 of each type, 20 from 2000 - 2009 and 20 from 2010 - 2019.

# Need to have text to review, as well as citation. So! Create a list of tuples. Each tuple represents
# one preamble. Should have (1) Term category (choices: "NORM", "STAT", "LEG"), (2) year, (3) citation, (4) text.

# After creating list (think it shouldn't be too long... a few thousand tops), randomly select each 20 by
# running through and creating a new list of qualifying tuples, then randomly reorder tuples and take first 20.

# Information required for citation: Title, Volume, Page, Date, codification location
# XML Structure:
# <FEDREG>
#   <VOL>95</VOL>
#   ...
#   <RULES>
#       <RULE>
#           <PREAMB>
#               <PRTPAGE P="12627"/>
#               <AGENCY TYPE="F">NUCLEAR REGULATORY COMMISSION</AGENCY>
#               <CFR>10 CFR Part 2</CFR>
#               <SUBJECT>Interlocutory Review of Rulings on Requests...</SUBJECT>
#           <DATE>December 4, 2000.</DATE>

# NOTE: PRTPAGE is a weird element, it will appear at arbitrary levels whenever there's a page flip.
# Need to use XPath search in order to look through all descendant levels or will end up missing pages.




import calendar
import random
import xml.etree.ElementTree as ET
import os
from Text_Scoring import textualist_count, leg_hist_count, normative_count, statutory_count, document_word_count, \
	pre_process_fed_reg, is_entirely_interpretative, is_entirely_legislative, commenter_list, commenter_yes, \
	get_reg_length, statutory_yes, leg_hist_yes, normative_yes, normative_list, statutory_list, leg_hist_list



# GLOBAL VARIABLES

starting_directory = "C:/Users/thech/Documents/Data - Fed Reg"
global_output_file_folder = "C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/Random Preamble Folder/"




# XML Hierarchy in Fed Reg:
# <RULES>
#   <RULE>
#       <PREAMB>
#           <AGENCY>
#               <SUBAGY>
#       <SUPLINF>
#           <P>
#           <P> (etc.)
#           <REGTEXT>
#               <AUTH>
#           <REGTEXT> (etc.--only first regtext has AUTH?)

# This function will produce tuples from any XML file, and return the list of those tuples
def generate_tuples_from_file(xml_file_loc):

	tuple_list = []

	# Load .xml file into ET object
	tree = ET.parse(xml_file_loc)
	root = tree.getroot()

	# Extract year from filename
	filename = xml_file_loc.split("/")[-1]
	filename_without_extension = filename.split(".")[0]
	filename_split_list = filename_without_extension.split("-")  # should render ["FR", year:str, month:str, day:str]
	year = int(filename_split_list[1])
	month = int(filename_split_list[2])
	day_str = filename_split_list[3]

	vol_str = root.find('VOL').text

	# Tuple structure: (category:str, year:int, citation:str, text:str)

	# Add tuples to list
	for rules in root.findall('RULES'):

		for rule in rules.findall('RULE'):

			month_str = calendar.month_name[month]
			date_str = month_str + " " + day_str + ", " + str(year)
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
			# citation_text = ""

			preamble_text = ""

			for supplemental_info in rule.findall('SUPLINF'):

				for paragraph in supplemental_info.findall('P'):
					if paragraph.text != None:
						preamble_text = preamble_text + (paragraph.text) + "\n"

			processed_preamble_text = pre_process_fed_reg(preamble_text)

			if normative_yes(processed_preamble_text):
				tuple_list.append(("NORM", year, citation_text, processed_preamble_text))

			if statutory_yes(processed_preamble_text):
				tuple_list.append(("STAT", year, citation_text, processed_preamble_text))

			if leg_hist_yes(processed_preamble_text):
				tuple_list.append(("LEG", year, citation_text, processed_preamble_text))

			if commenter_yes(processed_preamble_text):
				tuple_list.append(("COMM", year, citation_text, processed_preamble_text))

	# Return list
	return tuple_list




# This function will recursively step through a directory and its subdirectories, take each file it finds, and run
# the specified function (default is parse_fed_reg_xml)
def parse_xml_subdirectories(root_loc: str = starting_directory, parse_function = generate_tuples_from_file):

	tuple_list = []

	# print(root_loc)
	dirnames = [d for d in os.listdir(root_loc) if not os.path.isfile(os.path.join(root_loc, d))]
	filenames = [f for f in os.listdir(root_loc) if os.path.isfile(os.path.join(root_loc, f))]
	# print(dirnames)
	# print(filenames)

	for dirname in dirnames:

		print ("Parsing: " + root_loc + "/" + dirname)

		tuple_list = tuple_list + parse_xml_subdirectories(root_loc + "/" + dirname)

	for filename in filenames:

		# print ("Parsing file: " + root_loc + "/" + filename)
		tuple_list = tuple_list + parse_function(root_loc + "/" + filename)

	return tuple_list



# This function will set up an output file and then run parse_xml_subdirectories.
def run_program():

	tuple_list = parse_xml_subdirectories()

	norm_2000s_list = []
	norm_2010s_list = []
	for (category, year, citation, text) in tuple_list:
		if category=="NORM" and year < 2010:
			norm_2000s_list.append((category, year, citation, text))
		elif category=="NORM" and year >= 2010:
			norm_2010s_list.append((category, year, citation, text))

	stat_2000s_list = []
	stat_2010s_list = []
	for (category, year, citation, text) in tuple_list:
		if category == "STAT" and year < 2010:
			stat_2000s_list.append((category, year, citation, text))
		elif category == "STAT" and year >= 2010:
			stat_2010s_list.append((category, year, citation, text))

	leg_2000s_list = []
	leg_2010s_list = []
	for (category, year, citation, text) in tuple_list:
		if category == "LEG" and year < 2010:
			leg_2000s_list.append((category, year, citation, text))
		elif category == "LEG" and year >= 2010:
			leg_2010s_list.append((category, year, citation, text))

	comm_2000s_list = []
	comm_2010s_list = []
	for (category, year, citation, text) in tuple_list:
		if category == "COMM" and year < 2010:
			comm_2000s_list.append((category, year, citation, text))
		elif category == "COMM" and year >= 2010:
			comm_2010s_list.append((category, year, citation, text))

	# Randomly reorder tuples
	# Seed randomizer for replicability
	# random.seed(1)
	random.shuffle(stat_2000s_list)
	# random.seed(2)
	random.shuffle(stat_2010s_list)
	# random.seed(3)
	random.shuffle(norm_2000s_list)
	# random.seed(4)
	random.shuffle(norm_2010s_list)
	# random.seed(5)
	random.shuffle(leg_2000s_list)
	# random.seed(6)
	random.shuffle(leg_2010s_list)
	# random.seed(7)
	random.shuffle(comm_2000s_list)
	# random.seed(8)
	random.shuffle(comm_2010s_list)

	# Open up file to write table containing terms and citations
	table_file = open(global_output_file_folder + "table.tsv", "w", encoding='utf-8')
	table_file.write("Terms\tCitation\n")

	# Sort term lists alphabetically, for convenience
	list.sort(normative_list)
	list.sort(statutory_list)
	list.sort(leg_hist_list)
	list.sort(commenter_list)

	# For each randomly selected tuple, write to a separate file
	table_file.write("Normative - 2000s\n")

	for i in range(20):

		if i < len(norm_2000s_list):

			(category, year, citation, text) = norm_2000s_list[i]
			output_file = open(global_output_file_folder + "norm - 2000s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which normative terms to search for
			output_file.write("Terms to search for: ")
			for term in normative_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Normative - 2010s\n")

	for i in range(20):

		if i < len(norm_2010s_list):

			(category, year, citation, text) = norm_2010s_list[i]
			output_file = open(global_output_file_folder + "norm - 2010s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which normative terms to search for
			output_file.write("Terms to search for: ")
			for term in normative_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Statutory - 2000s\n")

	for i in range(20):

		if i < len(stat_2000s_list):
			(category, year, citation, text) = stat_2000s_list[i]
			output_file = open(global_output_file_folder + "stat - 2000s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which statutory terms to search for
			output_file.write("Terms to search for: ")
			for term in statutory_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Statutory - 2010s\n")

	for i in range(20):

		if i < len(stat_2010s_list):
			(category, year, citation, text) = stat_2010s_list[i]
			output_file = open(global_output_file_folder + "stat - 2010s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which statutory terms to search for
			output_file.write("Terms to search for: ")
			for term in statutory_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Legislative History - 2000s\n")

	for i in range(20):

		if i < len(leg_2000s_list):
			(category, year, citation, text) = leg_2000s_list[i]
			output_file = open(global_output_file_folder + "leg - 2000s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which leg hist terms to search for
			output_file.write("Terms to search for: ")
			for term in leg_hist_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Legislative History - 2010s\n")

	for i in range(20):

		if i < len(leg_2010s_list):
			(category, year, citation, text) = leg_2010s_list[i]
			output_file = open(global_output_file_folder + "leg - 2010s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which leg hist terms to search for
			output_file.write("Terms to search for: ")
			for term in leg_hist_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")
			
			output_file.close()

	table_file.write("Commenter - 2000s\n")

	for i in range(20):

		if i < len(comm_2000s_list):
			(category, year, citation, text) = comm_2000s_list[i]
			output_file = open(global_output_file_folder + "comm - 2000s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which leg hist terms to search for
			output_file.write("Terms to search for: ")
			for term in commenter_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.write("Commenter - 2010s\n")

	for i in range(20):

		if i < len(comm_2010s_list):
			(category, year, citation, text) = comm_2010s_list[i]
			output_file = open(global_output_file_folder + "comm - 2010s - " + str(i) + ".txt", "w", encoding='utf-8')

			# Find which leg hist terms to search for
			output_file.write("Terms to search for: ")
			for term in commenter_list:
				if term in text:
					output_file.write(term + "\t")
					table_file.write(term + ", ")
			output_file.write("\n\n")

			output_file.write(citation + "\n\n" + text)
			table_file.write("\t" + citation + "\n")

			output_file.close()

	table_file.close()






# # # # #
# Runspace below

run_program()
