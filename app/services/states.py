"""US state names and postal abbreviations, shared by server and form."""

STATE_NAMES = dict(line.rsplit(":", 1) for line in """alabama:AL
alaska:AK
arizona:AZ
arkansas:AR
california:CA
colorado:CO
connecticut:CT
delaware:DE
florida:FL
georgia:GA
hawaii:HI
idaho:ID
illinois:IL
indiana:IN
iowa:IA
kansas:KS
kentucky:KY
louisiana:LA
maine:ME
maryland:MD
massachusetts:MA
michigan:MI
minnesota:MN
mississippi:MS
missouri:MO
montana:MT
nebraska:NE
nevada:NV
new hampshire:NH
new jersey:NJ
new mexico:NM
new york:NY
north carolina:NC
north dakota:ND
ohio:OH
oklahoma:OK
oregon:OR
pennsylvania:PA
rhode island:RI
south carolina:SC
south dakota:SD
tennessee:TN
texas:TX
utah:UT
vermont:VT
virginia:VA
washington:WA
west virginia:WV
wisconsin:WI
wyoming:WY
district of columbia:DC
d.c.:DC
washington dc:DC
washington d.c.:DC
washington, dc:DC
washington, d.c.:DC
puerto rico:PR
guam:GU
american samoa:AS
northern mariana islands:MP
us virgin islands:VI
u.s. virgin islands:VI""".splitlines())
