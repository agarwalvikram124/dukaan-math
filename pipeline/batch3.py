# Specs for the videos viewers asked for in comments. Run from the project root.
# Voiceovers go in voice/gemini/<id>.wav before building with pipeline/real.py.
import json
def F(topic, i): return f"footage/{topic}/{i}.mp4"

def breakdown(id, price, script, hook, scenes, stamps, left, volume, month_phrase, month):
    json.dump({"id": id, "price": price, "sizzle": 0.0, "script": script, "hook": hook, "hook_end": "So where",
               "scenes": scenes, "stamps": stamps, "left_phrase": left, "volume_phrase": volume,
               "month_phrase": month_phrase, "month": month, "end_phrase": "Which shop"},
              open(f"specs/{id}.json", "w"), indent=1)

t = lambda i: F("tailor", i)
breakdown("tailor", 400,
    "A viewer asked: how much does my tailor dad earn? Say one shirt costs four hundred rupees to stitch. So where does it go? Thread and buttons, thirty rupees. A helper, a hundred. Shop rent, sixty. Power and machine repair, twenty. A hundred and ninety rupees left. But stitch four shirts a day, and that's twenty two thousand a month. Which shop should we open up next?",
    "What does a<br>tailor earn?",
    [["", t(36302128), 0], ["Say one", t(37155811), 0], ["So where", t(36302127), 0], ["Thread and", t(36302128), 4], ["A helper", t(36302127), 6],
     ["Shop rent", t(40856097), 0], ["Power and", t(41306110), 4], ["A hundred and ninety", t(36302128), 8], ["But stitch", t(36302127), 11],
     ["and that's", t(37155811), 8], ["Which shop", t(40856097), 8]],
    [["Thread and", "−₹30", 370], ["A helper", "−₹100", 270], ["Shop rent", "−₹60", 210], ["Power and", "−₹20", 190]],
    "A hundred and ninety", "But stitch", "twenty two thousand", "₹22,800")

j = lambda i: F("juice", i)
breakdown("juice-shop", 50,
    "This glass of fruit juice costs fifty rupees. The shop keeps only ten. So where does it go? Fruit, twenty two rupees. Ice and sugar, four. The glass, three. The helper, five. Rent and power, six. Ten rupees left. But sell eighty glasses a day, and that's twenty four thousand a month. Which shop should we open up next?",
    "He keeps<br>only ₹10",
    [["", j(36892115), 9], ["The shop", j(38461430), 0], ["So where", j(36892115), 0], ["Fruit twenty", j(5935123), 3], ["Ice and", j(7656418), 0],
     ["The glass", j(7656423), 0], ["The helper", j(38461430), 4], ["Rent and", j(36892115), 4], ["Ten rupees", j(7656423), 4],
     ["But sell", j(36892115), 7], ["and that's", j(38461430), 7], ["Which shop", j(36892115), 11]],
    [["Fruit twenty", "−₹22", 28], ["Ice and", "−₹4", 24], ["The glass", "−₹3", 21], ["The helper", "−₹5", 16], ["Rent and", "−₹6", 10]],
    "Ten rupees", "But sell", "twenty four thousand", "₹24,000")

c = lambda i: F("cyber", i)
breakdown("cyber-cafe", 30,
    "One hour at a cyber cafe costs thirty rupees. The owner keeps only eight. So where does it go? Electricity, six rupees. Internet, three. Shop rent, nine. Repairs and new parts, four. Eight rupees left. But fill ten computers for eight hours a day, and that's nineteen thousand a month. Which shop should we open up next?",
    "He keeps<br>only ₹8",
    [["", c(9071009), 0], ["The owner", c(34719023), 0], ["So where", c(3626151), 0], ["Electricity six", c(9071009), 3], ["Internet three", c(3626151), 8],
     ["Shop rent", c(36175292), 0], ["Repairs and", c(34719023), 10], ["Eight rupees", c(9071009), 6], ["But fill", c(9071009), 1],
     ["and that's", c(3626151), 14], ["Which shop", c(36175292), 6]],
    [["Electricity six", "−₹6", 24], ["Internet three", "−₹3", 21], ["Shop rent", "−₹9", 12], ["Repairs and", "−₹4", 8]],
    "Eight rupees", "But fill", "nineteen thousand", "₹19,200")

k = lambda i: F("kitchen", i)
breakdown("cloud-kitchen", 250,
    "You pay two hundred and fifty rupees for this delivery. The cloud kitchen keeps only twenty. So where does it go? The delivery app, about sixty three rupees. Food, ninety. Packing, fifteen. Discounts and ads, thirty. Rent and cooks, thirty two. Twenty rupees left. But sell forty orders a day, and that's twenty four thousand a month. Which shop should we open up next?",
    "Kitchen keeps<br>only ₹20",
    [["", k(6613037), 0], ["The cloud", k(6613038), 0], ["So where", k(6613033), 0], ["The delivery app", k(31983535), 0], ["Food ninety", k(4253720), 0],
     ["Packing fifteen", k(6613033), 6], ["Discounts and", k(7362651), 0], ["Rent and", k(4253720), 9], ["Twenty rupees", k(6613037), 3],
     ["But sell", k(6613038), 4], ["and that's", k(6613033), 12], ["Which shop", k(31983535), 6]],
    [["The delivery app", "−₹63", 187], ["Food ninety", "−₹90", 97], ["Packing fifteen", "−₹15", 82], ["Discounts and", "−₹30", 52], ["Rent and", "−₹32", 20]],
    "Twenty rupees", "But sell", "twenty four thousand", "₹24,000")
