# Writes an object file representing a single opinion
import json
import os
from html.parser import HTMLParser
from bs4 import BeautifulSoup
import re
# import datefinder
# import datetime


def pre_process_TC(text):

	# Make the plain text entirely lowercase.
	text = text.lower()

	# Replace all whitespace with single spaces (to avoid problems with line breaks and multiple spaces).
	text = " ".join(text.split())

	return text

# Because some of the files don't have plain_text and only HTML, this function strips out HTML tags to produce
# plaintext
class MLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.fed = []
    def handle_data(self, d):
        self.fed.append(d)
    def get_data(self):
        return ''.join(self.fed)

def strip_tags(html):
    s = MLStripper()
    s.feed(html)
    return s.get_data()

# This method processes the opinion to lower-case and remove odd whitespace.
def pre_process(text):

    # Strip HTML tags, if any
    text = strip_tags(text)

    # Make the plain text entirely lowercase.
    text = text.lower()

    # Replace all whitespace with single spaces (to avoid problems with line breaks and multiple spaces).
    text = " ".join(text.split())

    # replace "petitioner" with "plaintiff"
    # self.plain_text = self.plain_text.replace("petitioner", "plaintiff")

    # replace "respondent" with "defendant"
    # self.plain_text = self.plain_text.replace("respondent", "defendant")

    # replace "commissioner" with "defendant"
    # self.plain_text = self.plain_text.replace("commissioner", "defendant")

    return text

def find_year_html(opinion_html, id):

    # Code using datefinder deprecated, datefinder sucks.
    # datetime_list = datefinder.find_dates(opinion_html)

    # try:
    #     first_datetime = next(datetime_list)

    #     if first_datetime != None:
    #         year = first_datetime.year
    #         print("Opinion #" + str(id) + " datefinder year: " + str(year))
    #         return year
    # except:
    #     print("No dates in opinion: " + str(id))

    date_decided_match = re.search(r"Decided .*?[0-9]\.", opinion_html)
    if date_decided_match:
        date_decided_str = date_decided_match.group(0)
        date_string = date_decided_str[len(date_decided_str) - 5:len(date_decided_str) - 1]
        try:
            date = int(date_string)
        except ValueError:
            # print("Invalid date_string: " + date_string + " for opinion: " + str(id))
            return 0

        if (date >= 1776 and date <= 2019):
            return date

    if opinion_html == "":
        # print("No year for this opinion: " + str(id))
        return 0

    soup = BeautifulSoup(opinion_html)
    date_tag = soup.find("p", class_="date")
    if date_tag == None:
        # print("No date tag in this opinion: " + str(id))
        return 0

    date_text = date_tag.getText()

    if date_text == None or len(date_text) < 4:
        # print("Date text too short: " + str(date_text) + " opinion: " + str(id))
        return 0

    if date_text[len(date_text) - 1] == ".":
        # print("Yup " + str(id) + " " + date_text)
        date_text = date_text[0:len(date_text)-1]

    dt_len = len(date_text)
    date_string = date_text[dt_len-4:dt_len]

    try:
        date = int(date_string)
    except ValueError:
        # print("Invalid date_string: " + date_string + " for opinion: " + str(id))
        return 0

    if (date < 1776 or date > 2020):
        # print("Date for opinion #" + str(id) + " is out of range: " + date_text)
        return 0

    return date


def find_year_plain_text(opinion_local_path):

    local_path = opinion_local_path

    if not local_path:
        return 0

    if local_path[0:3] == "pdf":
        year_of_opinion = int(local_path[4:8])
    elif local_path[0:4] == "html":
        # print(local_path)
        year_of_opinion = int(local_path[5:9])
    else:
        # print(local_path)
        year_of_opinion = 0

    return year_of_opinion


# This function will step through a folder passed to it and return an array of Opinions with the tag specified
file_path: str
tag: str
def load_opinion_from_court_listener_file(file_path, tag=None):

    # Parses as a JSON file and creates an Opinion object
    with open(file_path, encoding="utf8") as json_file:
        jsonData = json.load(json_file)
        # dateOfOpinion = jsonData["date_created"]
        # dateTimeOfOpinion = datetime.datetime.strptime(dateOfOpinion, '%Y-%m-%dT%H:%M:%S.%fZ')
        # print(dateTimeOfOpinion)

        html_text = None
        if jsonData["html"] != "" and isinstance(jsonData["html"], str):
            html_text = jsonData["html"]
        elif jsonData["html_lawbox"] != "" and isinstance(jsonData["html_lawbox"], str):
            html_text = jsonData["html_lawbox"]

        # Check to see if the file is just a daily agenda. If so, return None.
        if jsonData["download_url"] and "Todays.asp" in jsonData["download_url"]:
            print("Daily agenda file: " + str(jsonData["id"]))
            return None

        # Check to see if the plain_text from the JSON file has any values. If not, use html.
        if jsonData["plain_text"] == "" and html_text != None:
            year = find_year_html(html_text, jsonData["id"])
            if year == 0:
                year = find_year_plain_text(jsonData["local_path"])
            text_for_opinion = pre_process(html_text)
            current_opinion = Opinion(tag, year, text_for_opinion, jsonData["id"])
            return current_opinion

            # Add current_opinion to list, but ONLY IF it's a tax opinion
            # if current_opinion.isTaxOpinion():
            #     opinions_from_folder.append(current_opinion)
        elif jsonData["plain_text"] != "" and isinstance(jsonData["plain_text"], str):
            plain_text = jsonData["plain_text"]
            text_for_opinion = pre_process(plain_text)
            current_opinion = Opinion(tag, find_year_plain_text(jsonData["local_path"]), text_for_opinion, jsonData["id"])
            return current_opinion

            # print(jsonData["plain_text"])
            # Add current_opinion to list, but ONLY IF it's a tax opinion
            # if current_opinion.isTaxOpinion():
            #     opinions_from_folder.append(current_opinion)
        else:
            print("No information in file: " + file_path)
            return None

class Opinion:

    opinion_type: str
    opinion_year: int
    plain_text: str
    id: int
    taxpayer_wins: bool
    party: str

    def __init__(self, opinion_type, year, plain_text, id=0, taxpayer_wins=None, party=None):
        self.opinion_type = opinion_type
        self.opinion_year = year
        self.plain_text = plain_text
        self.id = id
        self.taxpayer_wins = taxpayer_wins
        self.party = party

    # This method determines whether or not the opinion concerns tax issues.
    # Current methodology: false if word "tax" occurs less than once.
    def isTaxOpinion(self):
        if self.plain_text.count("tax") < 2:
            return False

        return True

    # Returns true if there are at least two instances of "Certiorari denied" (fuzzy match), false otherwise.
    def is_cert_denial(self):
        is_cert = self.plain_text.count("certiorari denied.") >= 2
        if is_cert:
                print("Cert denial: " + str(self.id))
        return is_cert

    def generate_opinion(jsonl_opinion, opinion_type="tax", pre_process_method=pre_process_TC):

        date_string = jsonl_opinion["decision_date"]
        year_string = date_string[0:4]
        year = int(year_string)
        # Round up to the nearest even number
        # year = year + (year % 2)
        opinion_id = int(jsonl_opinion["id"])

        # Sometimes the opinion is empty, if so skip.
        if jsonl_opinion["casebody"]["data"]["opinions"]:
            op_plain_text = pre_process_method(jsonl_opinion["casebody"]["data"]["opinions"][0]["text"])
        # print(str(leg_hist_count(op_plain_text)))
        else:
            return None

        taxpayer_won = did_taxpayer_win(op_plain_text)

        if not jsonl_opinion["casebody"]["data"]:
            print("No data: " + jsonl_opinion)
            return None

        party_affiliation = None

        if jsonl_opinion["casebody"]["data"]["opinions"][0]["author"]:

            judge = correct_judge_name(jsonl_opinion["casebody"]["data"]["opinions"][0]["author"])
            if is_democrat(name=judge):
                party_affiliation = "dem"
            elif is_republican(name=judge):
                party_affiliation = "rep"


        return Opinion(opinion_type, year, op_plain_text, id=opinion_id, taxpayer_wins=taxpayer_won, party=party_affiliation)


def is_democrat(opinion_text=None, name=None):
	if name in democrat_judge_surnames:
		return True
	else:
		return False


def is_republican(opinion_text=None, name=None):
	if name in republican_judge_surnames:
		return True
	else:
		return False


republican_judge_surnames = ["beghe","chiechi","clapp","colvin","copeland","goeke","gustafson","haines","halpern", \
                             "hamblen","holmes","jacobs","korner","kroupa","laro","morrison","paris","parr","ruwe", \
                             "shields","urda","wells","whalen","wherry","wright","scott","rner", "laro", "sternhagen", \
                             "goffe", "korner", "van fossan", "drennen", "hall", "train", "williams", "whitaker", "wiles", \
                             "mulroney", "fisher", "forrester", "pierce", "quealy"]
democrat_judge_surnames = ["ashford","buch","chabot","fay","foley","gale","kerrigan","lauber","marvel","nega", \
                           "nims","parker","pugh","tannenwald","thornton","vasquez","raum", "harron", "mellott", "harlan", \
                           "tietjens", "tyson", "lemire", "kern", "disney", "wilbur", "opper", "johnson", "hoyt", \
                           "arnold", "featherston", "hill"]
nonpartisan_judge_surnames = ["irwin", "sterrett", "rice", "swift", "black", "cohen", "cantrel", "bruce", "murdock", \
                              "withey", "panuthos", "arundell", "atkins", "baar", "dawson", "gerber", "leech", "simpson", \
                              "smith", "turner", "unknown"]
all_judge_surnames = republican_judge_surnames + democrat_judge_surnames + nonpartisan_judge_surnames
unknown_judge_surnames = ["held", "hint", "hmo", "hnx jvdge", "hour", "hum", "iioxt", "it atm", "kaijm", "katjm", \
                          "pate", "piarron", "qepee", "ratoi", "eatoi", "ekman", "erce", "iioxr", "itoxt", "nlms", \
						  "soorr", "soott", "t?tmn3", "ttttt", "ttttt,", "tttttj", "twantt", "wxuss", \
                          "batrar", "berber", "boyle, p j opper", "cfflechl", "eaiot", "eauai", "ejsrn", "batovi", "bettce"]




# This method manually corrects judge names.
def correct_judge_name(name):

	for exclude_string in [".", "'", "’", ":", "-", "\"", "=", "/"]:
		name = name.replace(exclude_string, "")
	name = name.lower()
	name = " ".join(name.split())
	name = name.split(", j")[0]
	name = name.split(", tj")[0]
	name = name.split(", chief judge")[0]
	name = name.split(" judge")[0]
	name = name.split(", special")[0]

	# Arnold
	if "nold" in name:
		return "arnold"

	# Arundell
	if "arun" in name:
		return "arundell"
	if "deix" in name:
		return "arundell"
	if "dell" in name:
		return "arundell"
	if "unde" in name:
		return "arundell"
	if name in ["anunnell", "anunnell", "arttndbll"]:
		return "arundell"

	# Atkins
	if name.startswith("at"):
		return "atkins"

	# Baar
	if name in ["baár"]:
		return "baar"

	# Black
	if name.startswith("bl"):
		return "black"
	if name in ["rlack", "elack", "bdack", "buack"]:
		return "black"

	# Bruce
	if name.startswith("br"):
		return "bruce"
	if name.startswith("beu"):
		return "bruce"
	if name.startswith("bk"):
		return "bruce"
	if name in ["•bruce", "biiuce", "bhuce", "beiice", "b,ioe", "bnucn", "bice"]:
		return "bruce"

	# Buch
	if name in ["buen"]:
		return "buch"

	# Disney
	if name.startswith("di"):
		return "disney"

	# Drennen
	if "nnen" in name and "tan" not in name:
		return "drennen"
	if "w m dren" in name:
		return "drennen"
	if name in ["dkennbn", "drennan", "drunken", "deennbn", "deennek"]:
		return "drennen"

	# Fay
	if name.startswith("fa"):
		return "fay"

	# Featherston
	if name.startswith("feat"):
		return "featherston"
	if name in ["fbatheeston"]:
		return "featherston"

	# Fisher
	if name.startswith("fishe"):
		return "fisher"
	if name in ["fisiier"]:
		return "fisher"

	# Forrester
	if name.startswith("for") or name.startswith("foe") or name.startswith("fok"):
		return "forrester"
	if name in ["poreester"]:
		return "forrester"

	# Goffe
	if name.startswith("go"):
		return "goffe"

	# Hall
	if name.startswith("halt"):
		return "hall"

	# Halpern
	if name in ["halpeen", "hat pern", "hatpfrn", "hatpern"]:
		return "halpern"

	# Harlan
	if name in ["hablan", "haelan"]:
		return "harlan"

	# Harron
	if name.startswith("hak"):
		return "harron"
	if name in ["habhon", "habkon", "habron", "haeeon", "haehon", "haekon", "hahron", "haiíron", "harbon", "harhon", \
				"hariiox", "harrow", "hárron", "iiarron", "iíarron", "haeron", "hareon", "harkon"]:
		return "harron"

	# Hoyt
	if name in ["hott"]:
		return "hoyt"

	# Irwin
	if name in ["iewin", "inwin", "irwtn", "ihwin", "erwin", "ikwin"]:
		return "irwin"

	# Goeke
	if name.startswith("goe"):
		return "goeke"

	# Kern
	if name in ["kf,rn", "keen", "kekn", "kfkn", "kjern"]:
		return "kern"

	# Korner
	if name in ["h3rner", "kdrner", "kórner", "körner", "horner"]:
		return "korner"

	# Laro
	if name in ["laeo"]:
		return "laro"

	# Leech
	if name in ["leecii", "leeoii"]:
		return "leech"

	# Lemire
	if name.startswith("lem"):
		return "lemire"
	if name in ["lsmire", "le mere", "lbmike", "eemire"]:
		return "lemire"

	# Mellott
	if name in ["mello it", "melloit", "meulott", "mjellott"]:
		return "mellott"

	# Mulroney
	if name.startswith("mul"):
		return "mulroney"
	if name in ["muukonet", "mutjronev", "muuroney", "mumoney", "muiironet", "muironey", "mulrone", \
	            "mtjuroney", "mtcjxroney", "mtjleonet", "mtjlkoney", "mtjlroney", "mtjuroney", \
	            "molkoney", "muironex"]:
		return "mulroney"

	# Murdock
	if name.startswith("mur"):
		return "murdock"
	if name in ["mukdock", "mtodock", "mubdock", "muedock", "mukdook", "mupdock", "muudock", "muhdock", \
	            "muedoce", "mtjrdock", "mtjrdook", "mtjrdocii", "mttbdock", "mttjrdock", "mttrdock", \
	            "mtxrdock", "mtjbdock", "mtjedock", "mtiedook"]:
		return "murdock"

	# Opper
	if name.startswith("o"):
		return "opper"
	if name in ["upper"]:
		return "opper"

	# Pierce
	if name.startswith("pie"):
		return "pierce"
	if name in ["pderce", "pjerce", "pmrce", "prerce", "pxerce", "pxercej", "pleece"]:
		return "pierce"

	# Quealy
	if name.startswith("qu"):
		return "quealy"
	if name in ["qixealx", "qtjealy", "qttealy", "qtteatv"]:
		return "quealy"

	# Raum
	if name in ["baum", "naum", "raijm", "rattm", "raum;", "raumj", "paum", "riatjm", "jraum", "eaum", "eatjm", "ratjm", "raumc", "kaum"]:
		return "raum"

	# Rice
	if name in ["reuce", "riche", "rige", "rioe", "pice", "nice", "hice", "kice"]:
		return "rice"

	# Simpson
	if name.startswith("sim"):
		return "simpson"
	if name in ["sisipson"]:
		return "simpson"

	# Smith
	if name in ["smitii"]:
		return "smith"

	# Sternhagen
	if name in ["stbenhagen", "steknhagen", "stern hagen", "sternhagfn", "sternhagun", "stfbnhaoen", "steenhagen"]:
		return "sternhagen"

	# Sterrett
	if name in ["stbrrett", "steekett", "steerett", "stekrett", "sterkett", "stbkkett", "stebrett", \
	            "steeeett", "steehett", "stereett", "sterret"]:
		return "sterrett"

	# Tannenwald
	if name.startswith("tann"):
		return "tannenwald"

	# Tietjens
	if name.startswith("tie"):
		return "tietjens"
	if name in ["tbetjens", "tdgtjens", "tintjens", "tost jens"]:
		return "tietjens"
	if name == "tcetjens":
		return "tietjens"
	if name == "tdstjens":
		return "tietjens"
	if name == "teetjens":
		return "tietjens"
	if name == "tegtjens":
		return "tietjens"
	if name == "teitjens":
		return "tietjens"
	if name == "testjens":
		return "tietjens"
	if name == "tibtjens":
		return "tietjens"
	if name == "tietjuns":
		return "tietjens"
	if name == "tiltjens":
		return "tietjens"
	if name == "ttetjens":
		return "tietjens"
	if name == "tuetjens":
		return "tietjens"
	if name == "tugtjens":
		return "tietjens"
	if name == "txetjens":
		return "tietjens"
	if name == "tzetjens":
		return "tietjens"

	# Train
	if name in ["teain", "thain", "tkain"]:
		return "train"

	# Turner
	if name.startswith("tu"):
		return "turner"
	if name in ["tiirner", "tdener", "ttoner", "ttjener", "tornee", "türner", "toener", "ttxrner"]:
		return "turner"

	# Tyson
	if name in ["tvson", "ttson"]:
		return "tyson"

	# Van Fossan
	if name.startswith("van"):
		return "van fossan"
	if name in ["nan fossan", "• van fossan"]:
		return "van fossan"

	# Withey
	if "with" in name:
		return "withey"
	if "wtth" in name:
		return "withey"
	if name in ["wethby", "wituey", "wtehet", "wxthet", "wxthex", "witiiey"]:
		return "withey"

	# Wiles
	if name in ["■wiles"]:
		return "wiles"

	# Williams
	if name in ["willams"]:
		return "williams"

	# Unknown
	if name in unknown_judge_surnames:
		return "unknown"

	return name


def default_true(opinion_text=None, name=None):
	return True


def taxpayer_wins(opinion_text=None, name=None):
	if did_taxpayer_win(opinion_text) == True:
		return True
	else:
		return False


def irs_wins(opinion_text=None, name=None):
	if did_taxpayer_win(opinion_text) == False:
		return True
	else:
		return False


def did_taxpayer_win(text):

	sentences = text.split(".")

	taxpayer_wins_phrase_1 = ["decision", "entered", "petitioner"]
	taxpayer_wins_phrase_2 = ["grant", "petitioner's motion"]
	taxpayer_wins_phrase_3 = ["den", "respondent's motion"]
	taxpayer_wins_phrase_4 = ["order will be issued", "granting", "petitioner"]
	taxpayer_wins_phrase_5 = ["order will be issued", "denying", "respondent"]
	taxpayer_wins_phrases = [taxpayer_wins_phrase_1, taxpayer_wins_phrase_2, taxpayer_wins_phrase_3,
	                         taxpayer_wins_phrase_4, taxpayer_wins_phrase_5]

	irs_wins_phrase_1 = ["decision", "entered", "respondent"]
	irs_wins_phrase_2 = ["grant", "respondent's motion"]
	irs_wins_phrase_3 = ["deny", "petitioner's motion"]
	irs_wins_phrase_4 = ["order", "issued", "granting", "respondent"]
	irs_wins_phrase_5 = ["order", "issued", "denying", "petitioner"]
	irs_wins_phrases = [irs_wins_phrase_1, irs_wins_phrase_2, irs_wins_phrase_3, irs_wins_phrase_4, irs_wins_phrase_5]

	taxpayer_win_count = 0
	irs_win_count = 0

	for sentence in sentences:
		for phrase in taxpayer_wins_phrases:
			if all(word in sentence for word in phrase):
				taxpayer_win_count = taxpayer_win_count + 1

	for sentence in sentences:
		for phrase in irs_wins_phrases:
			if all(word in sentence for word in phrase):
				irs_win_count = irs_win_count + 1

	if taxpayer_win_count > 0 and irs_win_count == 0:
		return True
	elif irs_win_count > 0 and taxpayer_win_count == 0:
		return False
	else:
		# error_file = open("C:/Users/thech/Data/Results/no_clear_winner.txt", "a", encoding="utf-8")
		# error_file.write("Taxpayer win count = " + str(taxpayer_win_count) + "  -  IRS win count = " + str(irs_win_count))
		# error_file.write(text)
		# error_file.close()
		return None