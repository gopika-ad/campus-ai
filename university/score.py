import csv
# name, NIRF 2025 University score, median salary (lakh), % placed, tech focus, sensitive (medical/dental) data
# NIRF/salary/placed: dishastars.com/nirf-ranking/university (reproduces NIRF 2025)
# tech and health are OUR judgement: verify on each university's website. None = suspect value.
D = [
("Manipal Academy of Higher Education",69.3,8,58,.6,1),("BITS Pilani",67.2,17.7,89,1,0),
("Amrita Vishwa Vidyapeetham",67.1,7,58,1,1),("SRM IST",65.3,6.2,91,1,1),
("Saveetha (SIMATS)",65.0,7.5,64,.3,1),("VIT Vellore",64.6,9,68,1,0),
("Siksha 'O' Anusandhan",63.1,6,90,.6,1),("KIIT",62.9,9.7,97,1,1),
("Chandigarh University",61.3,7.5,79,1,0),("JSS AHER",60.0,9.8,52,.3,1),
("Amity University UP",59.7,3.5,12,.6,0),("Symbiosis International",59.2,12.7,78,.6,1),
("KL University",58.9,8.5,69,1,0),("Thapar Institute",58.9,None,82,1,0),
("Kalasalingam Academy",58.4,5.8,89,1,0),("SASTRA",58.1,7.6,88,1,0),
("Lovely Professional University",57.8,7.4,86,1,0),("UPES",54.4,6.5,85,1,0),
("Graphic Era",53.9,6.5,62,1,0),("NMIMS",52.5,20,100,.6,0),
("Sathyabama",52.5,6.3,94,1,.5),("Shiv Nadar University",52.2,12.6,59,.6,0),
("Manipal University Jaipur",51.6,7.5,81,1,0),("Jain University",51.0,5.2,61,.6,0),
("Christ University",50.9,6.7,93,.6,0)]
out = []
for name, nirf, sal, placed, tech, health in D:
    parts = [40*nirf/69.3, 25*tech, 15*placed/100, 10*min(sal or 7.5, 20)/20, 10*health]
    out.append([name, nirf, sal or "unverified", placed, tech, health,
                *[round(p, 1) for p in parts], round(sum(parts), 1)])
out.sort(key=lambda r: -r[-1])
with open("university/university_scores.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("rank university nirf_score median_salary_lakh placed_pct tech_focus health_data pts_academic pts_tech pts_placement pts_salary pts_data total".split())
    w.writerows([[i, *r] for i, r in enumerate(out, 1)])
for r in out[:7]:
    print(r[0], r[-1], r[6:11])
