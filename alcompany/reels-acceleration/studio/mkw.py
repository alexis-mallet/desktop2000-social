import json,sys
src=open('/tmp/alc/r2.html',encoding='utf-8').read()
def mk(name, emoji, group, members, AV, M, N, titles, date, clock, chip_label, lockfmt='Les vrais 🍻'):
    s=src
    s=s.replace('<div class="gi">🍻</div><div><b>Les vrais</b><small>Thomas, Inès, Karim, Léo, Sarah</small></div>',
                f'<div class="gi">{emoji}</div><div><b>{group}</b><small>{members}</small></div>')
    s=s.replace('<div class="dt">jeudi 18 juin</div><div class="ck">23:41</div>',f'<div class="dt">{date}</div><div class="ck">{clock}</div>')
    s=s.replace('Soutien : <span id="sp">50</span> %',f'{chip_label} : <span id="sp">50</span> %')
    a=s.index('const AV='); b=s.index('\n',a); s=s[:a]+'const AV='+json.dumps(AV,ensure_ascii=False)+';'+s[b:]
    a=s.index('const M='); b=s.index("[4.45,'ME','ok']];")+len("[4.45,'ME','ok']];"); s=s[:a]+'const M='+json.dumps(M,ensure_ascii=False)+';'+s[b:]
    a=s.index('const N='); b=s.index('\n',a); s=s[:a]+'const N='+json.dumps(N,ensure_ascii=False)+';'+s[b:]
    s=s.replace('<b>Les vrais 🍻</b>',f'<b>{group} {emoji}</b>')
    a=s.index('const TITLES='); b=s.index('\n',a); s=s[:a]+'const TITLES='+json.dumps(titles,ensure_ascii=False)+';'+s[b:]
    open(f'/tmp/alc/{name}.html','w',encoding='utf-8').write(s)
# W1 réveillon en famille
mk('w1','🎄','Famille ❤️','Maman, Papa, Tata Sylvie, Papi, Lucas',
   {"Maman":"#E0409A","Papa":"#FF8A00","Tata Sylvie":"#8B5CF6","Papi":"#18A957","Lucas":"#00A3C4"},
   [[0.05,'ME','Je vous dis ce soir : je lance mon app 🚀'],[.55,'Tata Sylvie','c’est comme Facebook ?'],[.95,'Papi','et ça paye ?'],[1.35,'Papa','tu devrais passer un concours'],
    [1.75,'Lucas','c’est toi qui m’as fait l’appli de tennis ? 😂'],[2.15,'Maman','il a toujours été créatif'],[2.55,'Tata Sylvie','mon fils il est chez EDF lui'],[2.95,'Papi','c’est une crypto ?'],
    [3.35,'Papa','on en reparle après la bûche'],[3.9,'TYP',''],[4.45,'ME','ok']],
   [[5.95,'Tata Sylvie','tu peux réparer mon imprimante ?'],[6.55,'Papa','mon collègue a téléchargé ton truc'],[7.15,'Papi','c’est toi dans le journal ?'],[7.75,'Lucas','tu me prends en stage ?'],[8.35,'Maman','j’ai toujours dit qu’il était créatif']],
   [[0,'J’ai annoncé mon app<br>au <em>réveillon :</em>'],[4.75,'Soutien :<br><em>0 %.</em>'],[5.7,'Un an<br><em>plus tard :</em>'],[9.45,'Envoie ça à ta<br><em>Tata Sylvie.</em>']],
   'mercredi 24 décembre','23:58','Soutien')
# W2 5 potes testeurs
mk('w2','🧪','Bêta testeurs','Thomas, Inès, Karim, Léo, Sarah',
   {"Thomas":"#FF8A00","Inès":"#E0409A","Karim":"#18A957","Léo":"#8B5CF6","Sarah":"#00A3C4"},
   [[0.05,'ME','Qui veut tester mon app ? 🙏 juste 2 minutes'],[.55,'Thomas','moi !!'],[.95,'Inès','grave, envoie'],[1.35,'Karim','je regarde ce soir'],
    [1.75,'Léo','c’est sur Android ?'],[2.15,'Sarah','ça veut que je crée un compte 😩'],[2.55,'Thomas','le lien marche pas'],[2.95,'Inès','c’est quoi déjà le mot de passe'],
    [3.35,'Karim','je regarde demain promis'],[3.9,'TYP',''],[4.45,'ME','ok']],
   [[5.95,'Karim','je regarde ce soir promis'],[6.55,'Thomas','tu peux me renvoyer le lien ?'],[7.15,'Inès','c’était quoi ton app déjà ?'],[7.75,'Léo','toujours pas sur Android ?'],[8.35,'Sarah','j’ai créé le compte !! (mdp oublié)']],
   [[0,'J’ai demandé à 5 potes<br>de <em>tester mon app :</em>'],[4.75,'Tests faits :<br><em>0.</em>'],[5.7,'Trois semaines<br><em>plus tard :</em>'],[9.45,'Tague le pote qui<br><em>« regarde ce soir ».</em>']],
   'lundi 12 janvier','22:14','Testeurs motivés')
# W3 résolution nouvel an
mk('w3','🥂','Nouvel An 🥂','Thomas, Inès, Karim, Léo, Sarah',
   {"Thomas":"#FF8A00","Inès":"#E0409A","Karim":"#18A957","Léo":"#8B5CF6","Sarah":"#00A3C4"},
   [[0.05,'ME','Ma résolution 2027 : je lance mon app 🚀'],[.55,'Inès','c’était déjà ta résolution 2026'],[.95,'Karim','et 2025'],[1.35,'Thomas','et 2024 😂'],
    [1.75,'Léo','moi ma résolution c’est le sport'],[2.15,'Sarah','on fait un pari ?'],[2.55,'Karim','si tu la lances je paye le resto'],[2.95,'Inès','tenu'],
    [3.35,'Thomas','screen fait 📸'],[3.9,'TYP',''],[4.45,'ME','ok']],
   [[5.95,'App Store','Ton app est en ligne 🎉'],[6.55,'Inès','attends QUOI'],[7.15,'Thomas','il l’a fait ???'],[7.75,'Léo','moi j’ai pas fait de sport'],[8.35,'Karim','bon. il est où le resto']],
   [[0,'Ma résolution 2027<br>devant <em>mes potes :</em>'],[4.75,'Ils y croient :<br><em>0 %.</em>'],[5.7,'Le 31 décembre<br><em>suivant :</em>'],[9.45,'C’est quoi<br><em>ta résolution ?</em>']],
   'vendredi 31 décembre','23:59','Ils y croient')
print('ok')
# W4 boss
mk('w4','💼','Équipe Marketing','Patrick (manager), Julie, Nadia, Théo',
   {"Patrick":"#FF8A00","Julie":"#E0409A","Nadia":"#18A957","Théo":"#8B5CF6"},
   [[0.05,'ME','Petite annonce : je lance mon app le soir 🚀'],[.55,'Patrick','le soir ?'],[.95,'Patrick','et tes slides de lundi ?'],[1.35,'Julie','c’est sur le temps de travail ? 😬'],
    [1.75,'Théo','c’est une app de quoi'],[2.15,'Nadia','mon beau-frère a essayé, il a tout perdu'],[2.55,'Patrick','on en parle à ton entretien annuel'],[2.95,'Théo','c’est une crypto ?'],
    [3.35,'Julie','courage hein'],[3.9,'TYP',''],[4.45,'ME','ok']],
   [[5.95,'Patrick','tu as 5 min ? pour ton app'],[6.55,'Julie','ma fille l’utilise tous les jours'],[7.15,'Théo','tu recrutes ?'],[7.75,'Nadia','mon beau-frère veut te parler'],[8.35,'Patrick','on pourrait la proposer à nos clients ?']],
   [[0,'J’ai dit à mon boss<br>que je lançais <em>mon app :</em>'],[4.75,'Ma carrière :<br><em>0 %.</em>'],[5.7,'Un an<br><em>plus tard :</em>'],[9.45,'Envoie ça au collègue<br>qui <em>doutait.</em>']],
   'jeudi 9 décembre','09:12','Ma carrière')
# W5 date
mk('w5','💬','Camille','en ligne',
   {"Camille":"#E0409A"},
   [[0.05,'Camille','et toi tu fais quoi le soir ?'],[.55,'ME','je code une app 🚀'],[.95,'Camille','ah.'],[1.35,'Camille','genre une app de rencontre ?'],
    [1.75,'ME','non une app pour'],[2.15,'Camille','tu fais ça tous les soirs ?'],[2.55,'Camille','même le samedi ?'],[2.95,'Camille','bon je dois y aller'],
    [3.35,'Camille','bonne chance pour ton app'],[3.9,'TYP',''],[4.45,'ME','ok']],
   [[5.95,'Camille','c’est toi l’app dont tout le monde parle ??'],[6.55,'Camille','ma coloc l’utilise'],[7.15,'Camille','tu fais quoi samedi ?'],[7.75,'Camille','c’était une blague le « bonne chance » hein'],[8.35,'Camille','tu codes ce soir ?']],
   [[0,'J’ai dit à mon date<br>que je codais <em>une app :</em>'],[4.75,'Intérêt :<br><em>0 %.</em>'],[5.7,'Six mois<br><em>plus tard :</em>'],[9.45,'Ça t’est déjà<br><em>arrivé ?</em>']],
   'samedi 19 juin','21:47','Intérêt')
