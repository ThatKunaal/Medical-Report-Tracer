// ALL VALUES ARE SYNTHETIC. Not real patient data.
export const SRC={
 MedlinePlus:{name:'MedlinePlus (U.S. National Library of Medicine)',url:'https://medlineplus.gov/lab-tests/'},
 WHO:{name:'World Health Organization',url:'https://www.who.int/'}}
export const TERMS=[
{id:'hb',name:'Hemoglobin',value:'13.5',unit:'g/dL',range:'12.0–15.5',src:'MedlinePlus',
 en:'A protein in red blood cells that carries oxygen around the body.',hi:'Yeh red blood cells ka protein hai jo body mein oxygen pahunchata hai.',
 why:'Measured to see how well blood can carry oxygen.',detail:'Hemoglobin is reported in grams per deciliter (g/dL). Reference ranges differ by age and sex, and each lab prints its own range on the report.'},
{id:'wbc',name:'WBC',value:'7.2',unit:'×10³/µL',range:'4.5–11.0',src:'MedlinePlus',
 en:'White blood cells, part of the body’s defence (immune) system.',hi:'White blood cells body ke immune system ka hissa hain.',
 why:'Counted as part of a routine complete blood count (CBC).',detail:'WBC stands for white blood cell count. A CBC report may also list sub-types such as neutrophils and lymphocytes.'},
{id:'rbc',name:'RBC',value:'4.7',unit:'×10⁶/µL',range:'4.2–5.4',src:'MedlinePlus',
 en:'Red blood cells, which carry oxygen from the lungs to the rest of the body.',hi:'Red blood cells phephdon se oxygen poori body tak le jaate hain.',
 why:'Counted in a CBC alongside hemoglobin.',detail:'RBC is the number of red blood cells in a volume of blood. It is read together with hemoglobin and hematocrit.'},
{id:'plt',name:'Platelets',value:'250',unit:'×10³/µL',range:'150–400',src:'MedlinePlus',
 en:'Tiny cell fragments that help blood form clots.',hi:'Chhote cell fragments jo blood clot banane mein madad karte hain.',
 why:'Counted in a CBC to see how many clotting cells are present.',detail:'Platelets (thrombocytes) are made in bone marrow. The count is given per microlitre of blood.'},
{id:'glu',name:'Glucose',value:'92',unit:'mg/dL',range:'70–99 (fasting)',src:'WHO',
 en:'The main sugar in the blood, which the body uses for energy.',hi:'Blood mein maujood sugar jo body ko energy deti hai.',
 why:'Measures the amount of sugar in blood at the time of the test.',detail:'“Fasting” means no food for several hours before the sample. The report usually states whether the sample was fasting or random.'},
{id:'chol',name:'Cholesterol',value:'180',unit:'mg/dL',range:'<200',src:'MedlinePlus',
 en:'A waxy, fat-like substance found in blood and needed to build cells.',hi:'Blood mein paya jaane wala fat jaisa padarth jo cells banane mein kaam aata hai.',
 why:'Measured as part of a lipid profile.',detail:'A lipid profile often lists total cholesterol, HDL, LDL and triglycerides as separate lines.'},
{id:'creat',name:'Creatinine',value:'0.9',unit:'mg/dL',range:'0.6–1.2',src:'MedlinePlus',
 en:'A waste product made by muscles and filtered out of the blood by the kidneys.',hi:'Muscles se bannewala waste product jise kidneys blood se filter karti hain.',
 why:'Measured to learn how the kidney filtering step is reported.',detail:'Creatinine is often shown with eGFR, a calculated value that uses creatinine, age and sex.'},
{id:'vitd',name:'Vitamin D',value:'32',unit:'ng/mL',range:'30–100',src:'WHO',
 en:'A vitamin that helps the body absorb calcium for bones.',hi:'Ek vitamin jo bones ke liye calcium absorb karne mein madad karta hai.',
 why:'Measured to see the level of vitamin D circulating in blood.',detail:'Labs usually report 25-hydroxyvitamin D. Units can be ng/mL or nmol/L, so check the unit printed on the report.'}]
export const HISTORY=[
{id:1,name:'Sample_CBC_Report.pdf',date:'2026-12-01',terms:4,type:'PDF'},
{id:2,name:'Sample_Lipid_Profile.png',date:'2026-11-24',terms:3,type:'PNG'},
{id:3,name:'Sample_Metabolic_Panel.pdf',date:'2026-11-10',terms:5,type:'PDF'},
{id:4,name:'Sample_VitaminD.jpg',date:'2026-10-28',terms:1,type:'JPG'}]
export const SUGGESTED=['What is Hemoglobin?','Explain WBC','What does Creatinine mean?','Explain Vitamin D']
