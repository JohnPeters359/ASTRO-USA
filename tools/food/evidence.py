from design import write
sources=[
 ('1','NASA OCHMO, carbon dioxide, total daily metabolic loads','0.82 kg O2 and 1.04 kg CO2 per person. Cross-check Mission Crew_totals.csv.','https://www.nasa.gov/wp-content/uploads/2023/03/co2-technical-brief-ochmo.pdf#page=6'),
 ('2','NASA JSC-67378 Rev. 1, table 1','Exploration screening, iron and ratios. Apply the signed mission standard before occupancy.','https://ntrs.nasa.gov/citations/20205008306'),
 ('3','Wheeler et al. 2008, Advances in Space Research 41, 706–713','Tables 1–2. Carbon estimated from harvest mass. O2 approximated by authors. We use separate modeled factors.','https://doi.org/10.1016/j.asr.2007.06.059'),
 ('4','NASA BVAD 2018 Rev. 1, 4-19 and 4-119','Moles O2 per mole C fixed under nominal assumptions. Different conditions and cultivars require measurement.','https://spacearchitect.org/pubs/NASA-TP-2015-218570-Rev1.pdf#page=209'),
 ('5','Wheeler et al., NASA Biomass Production Chamber','Aggregate 540 kg O2 per 739 kg CO2. Separate historical comparison.','https://ntrs.nasa.gov/citations/20040089951'),
 ('6','Wheeler, carbon balance in bioregenerative life support systems','Residue oxidation and closure. 95 and 99 percent are scenarios only.','https://pubmed.ncbi.nlm.nih.gov/12578002/'),
 ('7','USDA SR28 / SR Legacy','NDB 20481, 16108, 11352, 11568, 11529, 16390 and 20444. Dry or raw before cooking, except roasted peanut.','https://fdc.nal.usda.gov/download-datasets/'),
 ('8','USDA SR28, raw turnip greens 11568','Nutrients per 100 g, missing analytes given zero credit. Yield 60 g fresh per m2 per day is a qualification target at 53% of BPC lettuce.','https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=2188'),
 ('9','Hydroponic peanut, NASA NTRS','350 g dry seed per m2. 110 days from independent trial. HI 0.35 transferred from soybean.','https://ntrs.nasa.gov/citations/20040089163'),
 ('10','Georgia Red peanut, Acta Horticulturae 548','Duration and lighting comparison. No flight yield qualification.','https://doi.org/10.17660/ActaHortic.2001.548.37'),
 ('11','Rice yield, HortScience 28 (1993), 531c','Ai-Nan-Tsao 12.87 g dry grain per m2 per day. Separate illumination, cycle and height assumptions.','https://doi.org/10.21273/HORTSCI.28.5.531c'),
 ('12','Frantz and Bugbee, USU, Super Dwarf rice','20 cm compact cultivar and 50% harvest index. Similar yield is a transfer assumption.','https://digitalcommons.usu.edu/cpl_dwarfcrops/13/'),
 ('13','Rice photoperiod study, NASA NTRS','76-day comparison only.','https://ntrs.nasa.gov/citations/20040089007'),
 ('14','NASA waste conversion comparison, table 3','234 g dry feces per six per day, carbon fraction 0.4189. Only a mass ceiling.','https://ntrs.nasa.gov/citations/20040014970'),
 ('15','Meilleur et al., Sustainability 15 (2023) 16740','Oyster respiration comparator, 53.5 micrograms CO2 per wet kg per second. No edible or vitamin credit.','https://doi.org/10.3390/su152416740'),
 ('16','Kusuma et al., Horticulture Research (2020)','Lighting efficacy comparison. Delivery of 80 percent assumed.','https://doi.org/10.1038/s41438-020-0283-7'),
 ('17','ASTRO-USA Life Support, §§ 2–10, 24–28 and appendices','Menu and mission targets, 17% packaging by gross mass, chemical proxies, reserve and freight. References 82–95. Costs are inherited cases.','../../moon-base-challenge/life-support/ASTRO-USA_Life_Support.pdf'),
 ('18','Rack references C1, C4–9, NASA backup reference A1–A9','Profiles, pump and lighting price proxies, wages and power. No supplier quotes.','../farm/Farm-sources.csv'),
 ('19','NIH Office of Dietary Supplements, vitamin B12','No dependable unfortified plant credit.','https://ods.od.nih.gov/factsheets/VitaminB12-HealthProfessional/'),
 ('20','FDA, fresh produce hazard guidance','Segregation and contamination control. Facility review still open.','https://www.fda.gov/media/117526/download'),
 ('21','NASA ECLSS','Independent oxygen generation and clean air reserve as a separate engineering requirement.','https://www.nasa.gov/reference/environmental-control-and-life-support-systems-eclss/'),
 ('22','NIH choline fact sheet','Adequate intake and food sources.','https://ods.od.nih.gov/factsheets/choline-consumer/'),
 ('23','NIH calcium fact sheet','40% carbonate calcium mass comparison.','https://ods.od.nih.gov/factsheets/calcium-HealthProfessional/')]
write('Evidence-11','ID,Reference,Use,Link',sources)
write('Boundaries','Zone,In,Out,Hold condition',[
 ('66 bays','Approved seed, tested nutrient stream, filtered gas','Traceable crop, condensate, separate residue','Hold for leak, uncertain nutrient quality, sensor or contamination fault'),
 ('M-B8','Segregated culinary work only','Sealed samples or rejected waste','Keep air and drains isolated. Verify containment and particulate control.'),
 ('U-A5','Research and repair only','Held lab material','Never route product, drainage or tools into meal preparation'),
 ('PK-01','Labeled crop lot','Released food to U-B4 or quarantined batch','No bypass. Segregate allergen tools and waste.'),
 ('C-A4','Rejected material and utility waste','Assayed utility streams only','Untreated waste has no direct route to food, crew air or potable store.'),
 ('ECL-01','Stored reserves and protected power','Backup oxygen and contaminant removal','Independent of crop output, science bus and mission control')])
write('Validation','Discipline,Test,Decision,Status,Owner,Measured,Review date',[[owner,step,gate,'OPEN','','','']for owner,step,gate in [
 ('Plant science','Repeat seed-to-harvest runs for each compact cultivar through turnover','Verify edible yield, nutrients, disease losses, usable seeds and processing yield before reducing stores'),
 ('Lighting','Measure 3 by 3 PPFD grid per tray at full canopy and meter branch energy','Check DLI, leaf temperature, access, dry space and crop clearance'),
 ('Life support','Compare 24-hour paired gas mass flow over complete crop cycles with biomass C and humidity','Resolve leaks, storage and dark periods. Demonstrate independent emergency response without crew.'),
 ('Food safety','Review iron, P to Ca, allergy, B12, salt, cooking losses and storage','Flight and dietetics release required'),
 ('Waste','Close dry matter, O2 demand, recovered CO2, NPK, trace gases and off-spec streams together','Credit only verified recovery. Trace each waste lot once.'),
 ('Mechanical','Full-size loaded tray, service and two-way evacuation mockup','Prove support, fire separation, clearance, exit routes and sealed transfers'),
 ('Operations','Exercise one rack, bay, whole building and total harvest loss','Keep full oxygen and food backup through longest credible outage and restart'),
 ('Electrical','Meter pumps, cooling and lighting through dark and winter periods','Confirm protection, shed order and independent power before sizing batteries')]])

