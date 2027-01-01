"""Local TF-IDF text similarity classifier for demo service requests."""
import re
import unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

EXAMPLES = {
 'Plumbing': 'leaking leak tap pipe water drain blocked blockage toilet flush plumber bathroom sink washbasin nal',
 'Electrical': 'electrician wiring switch switchboard board socket plug light lights bulb tubelight fan power electricity electrical spark sparking fuse mcb',
 'Cleaning': 'clean cleaning house home kitchen bathroom sofa deep cleaning dust dirty rooms',
 'Painting': 'paint painting walls room house painter wall colour color peeling',
 'AC Repair': 'ac air conditioner cooling gas servicing air conditioning',
 'Carpentry': 'carpenter wood wooden furniture door hinge lock drawer cupboard wardrobe broken chair table bed',
 'Washing Machine Repair': 'washing machine laundry washer spinning spin drum clothes',
 'Refrigerator Repair': 'fridge refrigerator freezer cooling compressor',
 'Pest Control': 'cockroach cockroaches ants insects termite termites rat rats mice mosquito mosquitoes bedbugs lizards pest infestation treatment',
 'Gardening': 'garden plants lawn grass overgrown trimming pruning gardening gardener',
 'Appliance Installation': 'install installation appliance new dishwasher oven geyser chimney fitting',
 'Home Sanitization': 'sanitize sanitization disinfect home disinfection germs virus sanitise',
}

# Filler and place words say nothing about which service is needed ("light is not working").
STOP_WORDS = ['a', 'am', 'an', 'and', 'are', 'at', 'be', 'been', 'can', 'do', 'does', 'for', 'from',
              'has', 'have', 'i', 'in', 'is', 'it', 'me', 'my', 'need', 'no', 'not', 'of', 'on',
              'our', 'please', 'the', 'there', 'to', 'want', 'we', 'with', 'work', 'working',
              'bathroom', 'home', 'house', 'kitchen', 'room', 'rooms']  # places, not services

# Small Hindi/Marathi vocabulary bridge. A word matches when it STARTS with a key,
# so Marathi endings such as नळाला or बागेतील still work.
ALIASES = {
 'नळ': 'tap', 'नल': 'tap', 'पानी': 'water', 'पाणी': 'water', 'गळत': 'leak', 'लीक': 'leak', 'टपक': 'leak',
 'पाइप': 'pipe', 'पाईप': 'pipe', 'शौचालय': 'toilet', 'टॉयलेट': 'toilet', 'तुंब': 'blocked', 'नाली': 'drain',
 'गटार': 'drain', 'प्लंबर': 'plumber',
 'बिजली': 'electricity', 'वीज': 'electricity', 'पंखा': 'fan', 'लाइट': 'light', 'लाईट': 'light', 'बल्ब': 'bulb',
 'स्विच': 'switch', 'इलेक्ट्रीशियन': 'electrician',
 'सफाई': 'cleaning', 'साफ': 'cleaning', 'स्वच्छ': 'cleaning',
 'पेंट': 'paint', 'रंग': 'paint', 'भिंत': 'wall', 'दीवार': 'wall',
 'एसी': 'ac',
 'बढ़ई': 'carpenter', 'सुतार': 'carpenter', 'दरवाज': 'door', 'दार': 'door', 'कपाट': 'cupboard',
 'अलमारी': 'cupboard', 'फर्निचर': 'furniture', 'फर्नीचर': 'furniture',
 'वॉशिंग': 'washing machine', 'फ्रिज': 'fridge',
 'कीड़': 'pest', 'कीटक': 'pest', 'झुरळ': 'cockroach', 'कॉकरोच': 'cockroach', 'तिलचट्ट': 'cockroach',
 'दीमक': 'termite', 'वाळवी': 'termite', 'मुंग्या': 'ants', 'चींटी': 'ants', 'चींटिय': 'ants', 'उंदीर': 'rats', 'चूह': 'rats',
 'बगीच': 'garden', 'बाग': 'garden', 'गवत': 'grass', 'घास': 'grass', 'पौध': 'plants', 'झाड': 'plants', 'माळी': 'gardener',
 'गीजर': 'geyser', 'गिझर': 'geyser', 'इंस्टॉल': 'install', 'इन्स्टॉल': 'install', 'बसवा': 'install', 'लगवा': 'install',
 'सैनिटा': 'sanitize', 'सॅनिटा': 'sanitize', 'निर्जंतुक': 'disinfect', 'कीटाणु': 'germs',
 'कूलिंग': 'cooling', 'थंड': 'cooling', 'ठंड': 'cooling',
}


def translate(text):
    """Add English service words for any known Hindi/Marathi words in the text."""
    text = unicodedata.normalize('NFC', text)
    words = re.findall(r'[\u0900-\u097F]+', text)
    found = [english for word in words for key, english in ALIASES.items()
             if word.startswith(unicodedata.normalize('NFC', key))]
    if not found:
        return text
    return re.sub(r'[\u0900-\u097F]+', ' ', text) + ' ' + ' '.join(dict.fromkeys(found))


def recommend(text, services, providers, budget=None):
    text = translate(text)
    docs = [f'{s["name"]} {s["description"] or ""} {EXAMPLES.get(s["name"], "")}' for s in services]
    if not docs or not text.strip(): return None
    model = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r'(?u)\b\w+\b', stop_words=STOP_WORDS)
    matrix = model.fit_transform(docs + [text])
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    best = int(scores.argmax())
    if scores[best] < 0.08: return None
    service = services[best]
    matches = [p for p in providers if p['service_id'] == service['id']]
    if budget is not None: matches = [p for p in matches if p['price'] <= budget]
    matches.sort(key=lambda p: (-float(p['rating'] or 0), p['price']))
    return {'service': service, 'providers': matches[:3]}
