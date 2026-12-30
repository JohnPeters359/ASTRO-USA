"""Derive six-serving recipe cards, the galley ledger and 168-hour thermal input."""
import csv,json,math
from pathlib import Path
import numpy as np
from menu import meals
D=Path('primary-habitat/galley');D.mkdir(exist_ok=True)
def read(f):return list(csv.reader(Path(f+'.csv').open(encoding='utf-8-sig')))[1:]
def save(k,head,rows):
    with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(head.split(','));w.writerows([[round(x,6)if isinstance(x,float)else x for x in r]for r in rows])
names=['White wheat flour','Soybeans, dry basis','Potatoes','Turnip greens','Tomatoes','Roasted peanuts','White rice, dry']
slots=['Breakfast','Lunch','Dinner','Snack']
raw=read('tools/food/nutrient-inputs');nut=np.array([[float(r[j])for j in (2,3,4,9,6,7,8)] for r in raw if r[0]in('Energy','Protein','Fat','Carbohydrate','Fiber','Iron')])
assert nut.shape==(6,7)
crops=read('primary-habitat/water/Full-crops');buf=read('primary-habitat/water/Harvest-buffer')
recipe=[];daily=[];hours=[];portion=[];units=[r[0] for r in crops]
for i,r in enumerate(meals):
    day=i//4+1;j=i%4;g=r['g']
    v=nut@np.array(g)/100
    allg=['Wheat','Soy','','','','Peanut','']
    r.update(day=day,slot=slots[j],code='D'+str(day)+'-'+['B','L','D','S'][j],n=v.round(4).tolist(),
             allergens=' · '.join([u for u,w in zip(allg,g)if u and w])or 'Check shared tools',
             riceWater=g[-1]*6*1.75,soyFraction=round(g[1]/102,8))
    recipe.append([r['code'],r['slot'],r['name'],*[w*6 for w in g],r['riceWater'],r['water'],r['flavor'],r['mins'],r['kwh'],r['allergens'],r['gear'],*r['steps']])
    portion.append([r['code'],r['name'],*v])
for d in range(7):
    seq=meals[d*4:d*4+4];grams=np.array([r['g']for r in seq]).sum(axis=0)
    assert grams.tolist()==[80,102,510,283,150,109,312]
    # Allocate appliance energy to preparation windows, separate long soy prep. 15% trial vapor split.
    kw=np.zeros(24);kw[13:16]=[.95,.55,.5]
    for j,r in enumerate(seq):
        n=math.ceil(r['mins']/60)
        end=[7,12,18,16][j]
        kw[end-n:end]+=r['kwh']/n
    for h,p in enumerate(kw):hours.append([d+1,h,p,.15*p*3600/2450,.85*p])
    daily.append([d+1,*grams*6,round(sum(r['riceWater']for r in seq)/1000,4),sum(r['water']for r in seq)/1000,4.9,4.9+sum(r['riceWater']+r['water']for r in seq)/1000,kw.sum(),kw.max()])
stock=[[n,grams[i]*6,grams[i]*42/1000,float(crops[i][2])*7,float(crops[i][2])*7-grams[i]*42/1000,float(buf[i][7]),float(buf[i][8])]for i,n in enumerate(names)]
assert min(a[4] for a in stock)>0
mac=(nut@grams/100).round(4).tolist()
save('Recipes','Code,Meal,Dish,Flour g,Soy dry g,Potato g,Turnip greens g,Tomato g,Peanuts g,Rice dry g,Rice water mL,Extra water mL,Optional imported seasoning,Minutes excluding precooked beans,Trial kWh,Allergens,Equipment,Step 1,Step 2,Step 3,Step 4',recipe)
save('Per-serving','Code,Dish,kcal,Protein g,Fat g,Carbohydrate g,Fiber g,Iron mg',portion)
save('Weekly-pull','Ingredient,Daily g,Weekly kg,Planned weekly yield kg,Average surplus kg,Stage 12 timing stock kg,Single outage stock kg',stock)
save('Galley-days','Day,Flour g,Soy dry g,Potato g,Greens g,Tomato g,Nuts g,Rice dry g,Rice water L,Extra water L,Bean soak and cook L,Total L before washing,Trial kWh,Hourly peak kW',daily)
save('Galley-hours','Day,Hour,Electric kW,Vapor kg per h,Sensible kW',hours)
sources=[
 ('Virginia Cooperative Extension','Soaking and cooking dried soybeans','https://vtechworks.lib.vt.edu/bitstream/handle/10919/50190/348-040.pdf?sequence=1#page=7'),
 ('Food Standards Agency','Chilling and reheating rice','https://www.food.gov.uk/print/pdf/node/4286#page=2'),
 ('USDA Food Safety and Inspection Service','Reheating leftovers','https://ask.fsis.usda.gov/article/What-methods-of-reheating-food-are-safe'),
 ('FoodSafety.gov','Cleaning, separation and chilling','https://www.foodsafety.gov/keep-food-safe/4-steps-to-food-safety'),
 ('FDA','Handling raw flour','https://www.fda.gov/food/buy-store-serve-safe-food/handling-flour-safely-what-you-need-know'),
 ('FDA','Produce washing and preparation','https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-produce-safely'),
 ('FDA','Allergens and labeling','https://www.fda.gov/consumers/consumer-updates/have-food-allergies-read-label'),
 ('FDA','Peanut processing and Salmonella','https://www.fda.gov/regulatory-information/search-fda-guidance-documents/guidance-industry-measures-address-risk-contamination-salmonella-species-food-containing-peanut'),
 ('Health Canada','Potato selection and glycoalkaloids','https://www.canada.ca/en/health-canada/services/food-nutrition/reports-publications/food-safety/glycoalkaloids-foods.html'),
 ('NASA JSC-67378','Exploration nutrition planning comparison','https://ntrs.nasa.gov/citations/20205008306')]
save('Galley-references','Publisher,Subject,URL',sources)
guides=[
['Start with the dry weight','Weights are for the edible portion. Use milled white flour and rice, washed potatoes and trimmed greens and tomatoes. Weigh dry soybeans before soaking. Use shelled, unsalted, dry-roasted peanuts released as ready to eat. The seven crop products supply all counted food.'],
['Cook the soybeans ahead','For six people, sort and rinse 612 g dry soybeans. Cover with 2.1 L potable water in a large pot. Refrigerate at 4 °C or colder for 8–12 hours. Drain and rinse. Cover with 2.8 L fresh water. Bring to a full boil, then simmer 2–3 hours or longer, adding water to keep beans submerged. Use only fully cooked beans that mash easily. Drain and weigh the batch.'],
['Divide by cooked yield','For each recipe, multiply the drained cooked weight by its share of the day’s dry soybeans. For example, if 612 g becomes 1,500 g cooked, the first lunch takes 312/612 of that batch, about 765 g. Portion into shallow containers, label and refrigerate promptly. Prepare tomorrow’s beans this afternoon. Reheat the allocated portion to 74 °C throughout.'],
['Cook the rice fresh','Use the rice water printed on each card in addition to the extra recipe water. For the trial long-grain rice use 1.75 mL per gram dry. Bring to a boil, cover and cook on low for 15–18 minutes. Check for tender grains and no hard center. Rest covered off heat for 10 minutes. Fluff and divide evenly. Adjust for your variety. Day 5 porridge uses a different method.'],
['Make the peanut paste','Use a clean grinder on a released batch of dry-roasted peanuts. Pulse to crumbs, then blend in short bursts, scraping between runs until oils release. For a sauce, stir in the recipe’s warm water gradually. No oil or additional peanut butter is required. Keep dry crumbs in closed vessels and use dedicated allergen tools.'],
['Service and storage','Wash hands and produce under safe running water. Never taste uncooked flour or dough. Heat every reheated portion to at least 74 °C. Cool rice in shallow portions within one hour, refrigerate at 4 °C or colder, use within 24 hours and reheat only once. Refrigerate other perishables within two hours, or one hour above 32 °C. Discard food with an uncertain history.']]
caution='Ground analog recipes for an approved electric galley at normal Earth pressure. Use potable water and food cleared for crew consumption. Wheat, soy and peanuts share this galley. The menu exceeds the project iron target and needs dietitian review and separate nutrient supplies, including vitamins D and B12.'
payload=dict(meals=meals,names=names,slots=slots,stock=stock,daily=daily,mac=mac,refs=sources,guides=guides,caution=caution)
Path('website/galley15.js').write_text('const GALLEY15='+json.dumps(payload,ensure_ascii=False,default=lambda n:n.item(),separators=(',',':'))+';\n')
if __name__=='__main__':print(mac,'water L, kWh and peak',[(round(a[-3],2),a[-2],a[-1])for a in daily],len(meals))
