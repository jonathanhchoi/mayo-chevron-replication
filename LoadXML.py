# Purpose of this program is to read XML files downloaded from the Federal Register website, and extract data features
# from them, to be written into an output .csv file for analysis in R.
# Output columns: (agency: str, year: int, month: int, day: int, word_count: int, textualist_count: int,
#                   purposivist_count: int, normative_count: int, statutory_count: int, tax_reg_dummy: int
#                   interp_dummy: int, leg_dummy: int, reg_length: int, asterisks_dummy: int, commenter_count: int)

# Normative count is excluding tax-specific terms.



import xml.etree.ElementTree as ET
import textstat
import os
from Text_Scoring import textualist_count, leg_hist_count, normative_count, statutory_count, document_word_count, \
	pre_process_fed_reg, is_interpretative, is_legislative, is_entirely_interpretative, is_entirely_legislative, \
	get_reg_length, has_three_asterisks, construct_citation, commenter_count



# GLOBAL VARIABLES

starting_directory = "C:/Users/thech/Documents/Data - Fed Reg"
global_output_file_loc = "C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/output_diff_stat.csv"




# This function will take any XML file formatted following Federal Register formatting, and output processed data from it
# into a specified output_file
def parse_fed_reg_xml(xml_file_loc: str, output_file_loc = global_output_file_loc):

	# Load .xml file into ET object
	tree = ET.parse(xml_file_loc)
	root = tree.getroot()

	# Extract year, month, and day from filename
	filename = xml_file_loc.split("/")[-1]
	filename_without_extension = filename.split(".")[0]
	filename_split_list = filename_without_extension.split("-") # should render ["FR", year:str, month:str, day:str]
	year = int(filename_split_list[1])
	month = int(filename_split_list[2])
	day = int(filename_split_list[3])

	# List containing tuples
	reg_list = []

	# Tuple structure: (agency:str, year:int, month:int, day:int, str = preamble text, tax_reg_dummy: int, interp_dummy: int,
	# leg_dummy: int, reg_length: int, asterisks_dummy: int)

	# Add tuples to list
	for rules in root.findall('RULES'):

		for rule in rules.findall('RULE'):

			preamble = rule.find('PREAMB')
			agency = preamble.find('AGENCY').text.lower()

			# If the preamble is just a correct, skip it.
			# subject = preamble.find('SUBJECT').text.lower()
			# if "correction" in subject:
			#	continue

			if preamble.find('SUBAGY') != None:
				agency = preamble.find('SUBAGY').text.lower()

			# Sanitize agency name
			agency = agency.replace(",", "").strip()

			preamble_text = ""

			for supplemental_info in rule.findall('SUPLINF'):

				for paragraph in supplemental_info.findall('P'):
					if paragraph.text != None:
						preamble_text = preamble_text + (paragraph.text) + "\n"
			# print(paragraph.text)

			# print(supplemental_info.text)

			# print(ET.tostring(supplemental_info, encoding='utf8').decode('utf8'))

			if agency == "internal revenue service":
				tax_reg_dummy = 1
			else:
				tax_reg_dummy = 0

			if is_entirely_interpretative(rule) == True and tax_reg_dummy == 1:
				interp_dummy = 1
			else:
				interp_dummy = 0

			if is_entirely_legislative(rule) == True and tax_reg_dummy == 1:
				leg_dummy = 1
			else:
				leg_dummy = 0

			if tax_reg_dummy == 1 and has_three_asterisks(rule) == True:
				asterisks_dummy = 1

				#for getting citations for paper
				vol_str = root.find('VOL').text
				# print(construct_citation(rule, day, month, year, vol_str))

			else:
				asterisks_dummy = 0

			reg_length = get_reg_length(rule)

			#if asterisks_dummy == 0 and interp_dummy == 1:
			#	print(preamble_text)

			#	processed_preamble = pre_process_fed_reg(preamble_text)

			#	for term in statutory_list:
			#		if term in processed_preamble:
			#			print(term)

			#	print("\n\n")

			reg_list.append((agency, year, month, day, preamble_text, tax_reg_dummy, interp_dummy, leg_dummy, reg_length, asterisks_dummy))

	# Open file to write output to
	output_file = open(output_file_loc, "a+")

	# Process data in reg_list and write to file
	for (agency, year, month, day, text, tax_reg_dummy, interp_dummy, leg_dummy, reg_length, asterisks_dummy) in reg_list:

		# Output columns: (agency: str, year: int, month: int, day: int, word_count: int, textualist_count: int,
		#                   purposivist_count: int, normative_count: int, statutory_count: int, tax_reg_dummy: int
		#                   interp_dummy: int, leg_dummy: int, reg_length: int, asterisks_dummy: int,
		#                   preamble_length: int, reading_level: float, commenter_count: int)

		processed_text = pre_process_fed_reg(text)
		if len(text) == 0:
			continue

		if agency == "":
			continue

		output_string = agency + ", "
		output_string = output_string + str(year) + ", "
		output_string = output_string + str(month) + ", "
		output_string = output_string + str(day) + ", "
		output_string = output_string + str(document_word_count(processed_text)) + ", "
		output_string = output_string + str(textualist_count(processed_text)) + ", "
		output_string = output_string + str(leg_hist_count(processed_text)) + ", "
		output_string = output_string + str(normative_count(processed_text)) + ", "
		output_string = output_string + str(statutory_count(processed_text)) + ", "
		output_string = output_string + str(tax_reg_dummy) + ", "
		output_string = output_string + str(interp_dummy) + ", "
		output_string = output_string + str(leg_dummy) + ", "
		output_string = output_string + str(reg_length) + ", "
		output_string = output_string + str(asterisks_dummy) + ", "
		output_string = output_string + str(len(text.split())) + ", "
		output_string = output_string + str(textstat.coleman_liau_index(text)) + ", "
		output_string = output_string + str(commenter_count(text))
		output_string = output_string + "\n"

		# print(output_string)
		# print(text)
		# print(textstat.text_standard(text, float_output=True))
		# print(textstat.syllable_count(text))
		# print(textstat.lexicon_count(text))
		# print(textstat.sentence_count(text))

		output_file.write(output_string)

	# Close output file
	output_file.close()



# This function will recursively step through a directory and its subdirectories, take each file it finds, and run
# the specified function (default is parse_fed_reg_xml)
def parse_xml_subdirectories(root_loc: str = starting_directory, parse_function = parse_fed_reg_xml):

	# print(root_loc)
	dirnames = [d for d in os.listdir(root_loc) if not os.path.isfile(os.path.join(root_loc, d))]
	filenames = [f for f in os.listdir(root_loc) if os.path.isfile(os.path.join(root_loc, f))]
	# print(dirnames)
	# print(filenames)

	for dirname in dirnames:

		print ("Parsing: " + root_loc + "/" + dirname)

		parse_xml_subdirectories(root_loc + "/" + dirname, parse_function=parse_function)

	for filename in filenames:

		# print ("Parsing file: " + root_loc + "/" + filename)
		parse_function(root_loc + "/" + filename)



# This function will set up an output file and then run parse_xml_subdirectories.
def run_program():
	# Get output file cleaned up and then execute program
	output_file = open(global_output_file_loc, "w")

	output_file.write("agency, year, month, day, word_count, textualist_count, purposivist_count, normative_count, statutory_count, " \
	                    + "tax_reg_dummy, is_interpretative, is_legislative, reg_length, asterisks_dummy, preamble_length, " \
	                    + "reading_level, commenter_count\n")
	output_file.close()

	parse_xml_subdirectories()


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

# This function will get a list of IRS regulations in the relevant period and print out their numbers.
def get_IRS_regs(xml_file_loc):

	# print("Called get_IRS_regs")

	# Load .xml file into ET object
	tree = ET.parse(xml_file_loc)
	root = tree.getroot()

	# Tuple structure: (agency:str, year:int, month:int, day:int, str = preamble text)

	# Add tuples to list
	for rules in root.findall('RULES'):

		for rule in rules.findall('RULE'):

			preamble = rule.find('PREAMB')
			agency = preamble.find('AGENCY').text.lower()

			if preamble.find('SUBAGY') != None:
				agency = preamble.find('SUBAGY').text.lower()

			# Sanitize agency name
			agency = agency.replace(",", "").strip()

			if agency == "internal revenue service":

				print("Tax reg!  " + rule.find("FRDOC").text)

				# preamble_text = ""

				for supplemental_info in rule.findall('SUPLINF'):

					print("SUPLINF")

					# for paragraph in supplemental_info.findall('P'):
					#	if paragraph.text != None:
					#		preamble_text = preamble_text + (paragraph.text) + "\n"

					auth_count = 1

					for regtext in supplemental_info.findall("REGTEXT"):

						print("REGTEXT")

						if is_interpretative(regtext):
							print  ("It's interpretative!")
							continue

						if is_legislative(regtext):
							print("It's legislative!")

						for hd in regtext.findall("HD"):
							print(hd.text)

						for auth in regtext.findall("AUTH"):

							auth_text = ""

							for paragraph in auth.findall("P"):

								auth_text = auth_text + paragraph.text

							print("Auth #" + str(auth_count) + " for " + rule.find("FRDOC").text + "  -  " + auth_text)

							auth_count = auth_count + 1

				if is_entirely_interpretative(rule):
					print("Is entirely interpretative!")





			# # # # # DEPRECATED - DISTINCTION BETWEEN INTEPRETATIVE AND LEGISLATIVE IS NOT NOTICE AND COMMENT

			# processed_text = pre_process_fed_reg(preamble_text)

			# print(agency)
			# if agency == "internal revenue service":

			#	if "comment" in processed_text:
			#		# print("Found one")
			#		print("LEGISLATIVE: " + rule.find("FRDOC").text)
			#	else:
			#		print("INTERPRETATIVE: " + rule.find("FRDOC").text)







# # # # #
# Runspace below

# parse_xml_subdirectories(parse_function=get_IRS_regs)

run_program()