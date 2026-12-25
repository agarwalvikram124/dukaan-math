# Specs for the Dec 30 - Jan 4 batch. Run from the project root.
import json
def F(topic, i): return f"footage/{topic}/{i}.mp4"

def breakdown(id, price, script, hook, scenes, stamps, left, volume, month_phrase, month):
    json.dump({"id": id, "price": price, "sizzle": 0.0, "script": script, "hook": hook, "hook_end": "So where",
               "scenes": scenes, "stamps": stamps, "left_phrase": left, "volume_phrase": volume,
               "month_phrase": month_phrase, "month": month, "end_phrase": "Which shop"},
              open(f"specs/{id}.json", "w"), indent=1)

def story(id, script, hook, hook_end, scenes, stamps):
    json.dump({"id": id, "kind": "story", "sizzle": 0.0, "script": script, "hook": hook, "hook_end": hook_end,
               "scenes": scenes, "stamps": stamps}, open(f"specs/{id}.json", "w"), indent=1)

h = lambda i: F("haircut", i)
breakdown("haircut", 100,
    "This haircut costs a hundred rupees. The barber keeps fifty two. So where does the rest go? Shop rent, twenty two rupees. The helper, fourteen. Creams and powder, six. Electricity and water, four. Blade and cleaning, two. Fifty two rupees left. But do twenty haircuts a day, and that's thirty one thousand a month. Which shop should we open up next?",
    "He keeps<br>₹52",
    [["", h(41362014), 0], ["The barber", h(37838712), 0], ["So where", h(41239139), 0], ["Shop rent", h(37770201), 0], ["The helper", h(37838712), 6],
     ["Creams and", h(41305011), 2], ["Electricity and", h(37838712), 11], ["Blade and", h(41362014), 4], ["Fifty two rupees", h(41305011), 9],
     ["But do", h(37838712), 15], ["and that's", h(41239139), 3], ["Which shop", h(41362014), 2]],
    [["Shop rent", "−₹22", 78], ["The helper", "−₹14", 64], ["Creams and", "−₹6", 58], ["Electricity and", "−₹4", 54], ["Blade and", "−₹2", 52]],
    "Fifty two rupees", "But do", "thirty one", "₹31,200")

s = lambda i: F("soda", i)
breakdown("nimbu-soda", 30,
    "This lemon soda costs thirty rupees. The seller keeps only eleven. So where does it go? Lemons, six rupees. Soda, seven rupees. That's more than the lemons! Sugar and masala, two. Ice, two. The glass, two. Eleven rupees left. But sell a hundred a day, and that's thirty three thousand a month, before rent. Which shop should we open up next?",
    "He keeps<br>only ₹11",
    [["", s(36892115), 9], ["The seller", s(36892115), 6], ["So where", s(36892115), 0], ["Lemons six", s(8541074), 6], ["Soda seven", s(36892115), 1],
     ["Sugar and", s(8677740), 0], ["Ice two", s(5501755), 2], ["The glass", s(8678582), 2], ["Eleven rupees", s(36892115), 11],
     ["But sell", s(36892115), 3], ["and that's", s(8677740), 3], ["Which shop", s(36892115), 8]],
    [["Lemons six", "−₹6", 24], ["Soda seven", "−₹7", 17], ["Sugar and", "−₹2", 15], ["Ice two", "−₹2", 13], ["The glass", "−₹2", 11]],
    "Eleven rupees", "But sell", "thirty three", "₹33,000")

b = lambda i: F("bhature", i)
breakdown("chole-bhature", 80,
    "This plate of chole bhature costs eighty rupees. The stall keeps only twenty four. So where does it go? Flour and curd, ten rupees. The chole, eighteen. Frying oil, fourteen. Pickle and onion, six. Gas and plate, eight. Twenty four rupees left. But sell eighty plates a day, and that's fifty seven thousand a month, before rent and staff. Which shop should we open up next?",
    "He keeps<br>only ₹24",
    [["", b(38107325), 0], ["The stall", b(30334029), 0], ["So where", b(38107325), 3], ["Flour and", b(38107325), 6], ["The chole", b(37331734), 4],
     ["Frying oil", b(38107325), 1], ["Pickle and", b(37331734), 0], ["Gas and", b(30334029), 5], ["Twenty four rupees", b(34759503), 3],
     ["But sell", b(30334029), 9], ["and that's", b(38107325), 4], ["Which shop", b(38107325), 2]],
    [["Flour and", "−₹10", 70], ["The chole", "−₹18", 52], ["Frying oil", "−₹14", 38], ["Pickle and", "−₹6", 32], ["Gas and", "−₹8", 24]],
    "Twenty four rupees", "But sell", "fifty seven", "₹57,600")

o = lambda i: F("omelette", i)
breakdown("omelette", 40,
    "This bread omelette costs forty rupees. The stall keeps only ten. So where does it go? Two eggs, fourteen rupees. Bread, five. Onion and masala, three. Butter and oil, five. Gas and plate, three. Ten rupees left. But sell a hundred a day, and that's thirty thousand a month, before rent. Which shop should we open up next?",
    "He keeps<br>only ₹10",
    [["", F("bread",6288849), 0], ["The stall", o(36962907), 0], ["So where", o(36962907), 4], ["Two eggs", o(6288841), 3], ["Bread five", F("bread",36971553), 0],
     ["Onion and", o(36962907), 7], ["Butter and", o(6289316), 0], ["Gas and", o(36962907), 9], ["Ten rupees", o(6289315), 0],
     ["But sell", o(36962907), 2], ["and that's", o(6289315), 5], ["Which shop", F("bread",6288849), 4]],
    [["Two eggs", "−₹14", 26], ["Bread five", "−₹5", 21], ["Onion and", "−₹3", 18], ["Butter and", "−₹5", 13], ["Gas and", "−₹3", 10]],
    "Ten rupees", "But sell", "thirty thousand", "₹30,000")

p = lambda i: F("ironing", i)
breakdown("press-wala", 10,
    "Ironing one shirt costs ten rupees. The press wala keeps only three. So where does it go? Power or coal, three rupees. Space rent, two. Pick up and drop, one. Wear on the iron, one. Three rupees left. But press a hundred and fifty clothes a day, and that's thirteen thousand five hundred a month. Which shop should we open up next?",
    "He keeps<br>only ₹3",
    [["", p(36302139), 0], ["The press", p(40856097), 0], ["So where", p(36302138), 0], ["Power or", p(36302139), 6], ["Space rent", p(40856097), 6],
     ["Pick up", p(36302138), 6], ["Wear on", p(36302139), 12], ["Three rupees left", p(36302138), 10], ["But press", p(36302139), 17],
     ["and that's", p(40856097), 11], ["Which shop", p(36302138), 15]],
    [["Power or", "−₹3", 7], ["Space rent", "−₹2", 5], ["Pick up", "−₹1", 4], ["Wear on", "−₹1", 3]],
    "Three rupees left", "But press", "thirteen thousand", "₹13,500")

c = lambda i: F("cobbler", i)
breakdown("cobbler", 50,
    "This shoe repair costs fifty rupees. The cobbler keeps twenty. So where does the rest go? Leather, ten rupees. Glue and thread, eight. Polish, four. A spot on the road, five. Tools, three. Twenty rupees left. But fix twenty five shoes a day, and that's fifteen thousand a month. Which shop should we open up next?",
    "He keeps<br>₹20",
    [["", c(37101643), 0], ["The cobbler", c(38360033), 0], ["So where", c(39803308), 0], ["Leather ten", c(37101643), 4], ["Glue and", c(37101643), 7],
     ["Polish four", c(38360033), 3], ["A spot", c(38360033), 6], ["Tools three", c(39803308), 4], ["Twenty rupees", c(37101643), 9],
     ["But fix", c(39803308), 6], ["and that's", c(38360033), 1], ["Which shop", c(37101643), 1]],
    [["Leather ten", "−₹10", 40], ["Glue and", "−₹8", 32], ["Polish four", "−₹4", 28], ["A spot", "−₹5", 23], ["Tools three", "−₹3", 20]],
    "Twenty rupees", "But fix", "fifteen thousand", "₹15,000")

n = lambda i: F("haldiram", i)
story("story-haldiram",
    "This snack giant started as one small shop in Bikaner. In 1937, Ganga Bhishen Agarwal, known as Haldiram, began selling sweets and namkeen. The shop grew, and a factory came up in Calcutta. Then came Jaipur in 1970, and later Delhi. By 2017, it was India's largest snack company. In 2025, investors valued it at nearly ten billion dollars. Which packet do you pick?",
    "One shop.<br>$10 billion", "In 1937",
    [["", n(35246006), 0], ["In 1937", n(34715629), 0], ["began selling", n(38858166), 0], ["The shop", n(34705975), 0], ["Then came", n(41340153), 0],
     ["By 2017", n(35084071), 0], ["In 2025", n(34705975), 2], ["Which packet", n(35246006), 5]],
    [["In 1937", "1937", None], ["Then came", "1970", None], ["By 2017", "2017", None], ["In 2025", "2025", None]])

d = lambda i: F("dabur", i)
story("story-dabur",
    "This brand's name means doctor Burman. In 1884, in Calcutta, S K Burman was an Ayurvedic practitioner. He made medicines for cholera and malaria. He often travelled by bicycle to sell them. People called him daktar Burman. Daktar plus Burman became Dabur. Nearly a century later, the family moved the business to Delhi. Which Dabur thing is in your home?",
    "Daktar +<br>Burman", "In 1884",
    [["", d(8666764), 0], ["In 1884", d(36136697), 0], ["He made", d(8176825), 0], ["He often", F("hero", 41455235), 0], ["People called", d(33601351), 8],
     ["Daktar plus", d(9154214), 0], ["Nearly a", d(35498036), 0], ["Which Dabur", d(37566925), 0]],
    [["In 1884", "1884", None], ["Daktar plus", "DABUR", None]])

e = lambda i: F("hero", i)
story("story-hero",
    "These brothers started by selling cycle parts. In 1944, the Munjal brothers opened a spare parts business in Amritsar. Then Partition hit business hard, and they moved to Ludhiana. In 1956, they took a bank loan of fifty thousand rupees and began making whole bicycles. They called them Hero. In the first year, they made six hundred and thirty nine. By 1986, Guinness named Hero the world's largest bicycle maker. Did you learn on one?",
    "A ₹50,000<br>loan", "In 1944",
    [["", e(15822198), 0], ["In 1944", e(34540514), 0], ["Then Partition", e(34723170), 0], ["In 1956", e(30409129), 0], ["They called", e(5446385), 0],
     ["In the first", e(15822198), 5], ["By 1986", e(34723170), 9], ["Did you", e(41455235), 0]],
    [["In 1944", "1944", None], ["In 1956", "1956", None], ["By 1986", "1986", None]])

m = lambda i: F("sandal", i)
story("story-mysore",
    "A world war gave India this famous soap. Mysore had plenty of sandalwood, and much of it went to Europe. Then the First World War stopped the exports. The wood kept piling up. So in 1916, the king of Mysore set up a soap factory in Bangalore. It made soap with real sandalwood oil. That was Mysore Sandal Soap, still made by a government company today. Have you used it?",
    "Born from<br>a war", "Mysore had",
    [["", m(7615783), 0], ["Mysore had", m(31912208), 0], ["Then the", m(35853514), 0], ["The wood", m(34442016), 0], ["So in", m(31912208), 4],
     ["It made", m(7032163), 0], ["That was", m(7250223), 0], ["Have you", m(7250825), 0]],
    [["So in", "1916", None]])
