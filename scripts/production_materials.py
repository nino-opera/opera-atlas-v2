"""Curated additions to the production archive: cast, source and visual-document links.
Images/documents with unverified reuse permissions are linked to the rights-holder page,
not copied or embedded. This module is called by build_productions.py.
"""
from urllib.parse import urlparse
def src(name,url):return dict(name=name,url=url)
def item(kind,ka,en,it,url,credit):return dict(kind=kind,label=[ka,en,it],url=url,credit=credit)
def apply(projects):
    p={x['id']:x for x in projects}
    def cast(id, values, source=None, status=None, date=None):
        x=p[id]
        for role,name in values:
            if not any(c['name']==name for c in x['cast']):
                c=dict(role=role,name=name)
                if status:c['evidence']=status
                if date:c['date']=date
                if source:c['source']=source['url']
                x['cast'].append(c)
        if source and not any(s['url']==source['url'] for s in x['sources']):x['sources'].append(source)
    def media(id,*items):
        p[id].setdefault('media',[]).extend(items)
    cast('liege-rusalka-2024',[
      ('Rusalka','Corinne Winters'),('Prince','Anton Rositskiy'),('Foreign Princess','Jana Kurucová'),('Vodník','Evgeny Stavinsky'),('Forester','Jiří Rajniš'),('Kitchen boy','Hongni Wu'),('First Nymph','Lucie Kaňková'),('Second Nymph','Kateřina Hebelková'),('Third Nymph','Sofia Janelidze'),('Hunter','Alexander Marev')],p['liege-rusalka-2024']['sources'][0])
    cast('rome-moise-2010',[('Éliézer','Juan Francisco Gatell'),('Osiride','Riccardo Zanellato'),('Marie','Barbara Di Castri'),('Moïse','Ildar Abdrazakov'),('Pharaon','Nicola Alaimo'),('Aménophis','Eric Cutler'),('Aufide','Saverio Fiore')],p['rome-moise-2010']['sources'][0],date='02, 12.12.2010')
    cast('rome-moise-2010',[('Anaï','Erika Grimaldi')],p['rome-moise-2010']['sources'][0],date='12.12.2010')
    cast('bergen-capuleti-2016',[('Tebaldo','Christopher Tiesi'),('Capellio','Igor Gnidii'),('Lorenzo','Alexander Robin Baker')],p['bergen-capuleti-2016']['sources'][0])
    cast('verona-nabucco-2017',[('Nabucco','George Gagnidze'),('Ismaele','Rubens Pelizzari'),('Zaccaria','Rafał Siwek'),('Abigaille','Susanna Branchini'),('High Priest','Nicolò Ceriani'),('Abdallo','Paolo Antognetti'),('Anna','Elena Borin')],src('Naxos · recording cast','https://www.naxos.com/CatalogueDetail/?id=BAC148'),status='recorded',date='08.2017')
    cast('milan-moise-2003',[('Moïse','Ildar Abdrazakov'),('Pharaon','Erwin Schrott'),('Aménophis','Giuseppe Filianoti'),('Anaï','Barbara Frittoli'),('Éliézer','Tomislav Mužek'),('Osiride','Giorgio Giuseppini'),('Aufide','Antonello Ceron'),('Voix mystérieuse','Maurizio Muraro')],src('Opera discography · 2003 cast','https://www.operadis-opera-discography.org.uk/CLROMOIS.HTM'),status='recorded')
    cast('milan-iphigenie-2002',[('Artemide','Genia Kühmeier'),('Achille','Stephen Mark Brown'),('Patrocle','Giovanni Battista Parodi'),('Secondo Generale Greco','Deyan Vatchkov'),('La Première Grecque','Alessandra Ruffini'),('Un’Altra Greca','Monica Tarone')],p['milan-iphigenie-2002']['sources'][1])
    cast('monaco-requiem-2020',[('Soprano','Silvia Dalla Benetta'),('Tenor','Riccardo Massi'),('Bass','Michele Pertusi')],p['monaco-requiem-2020']['sources'][0],date='02.02.2020')
    # The credited alternates are separate people, never a composite profile.
    for x in projects:
        split=[]
        for c in x['cast']:
            ns=c['name'].split(' / ')
            for n in ns:
                e={**c,'name':n}
                if len(ns)>1:e['evidence']='alternate'
                split.append(e)
        x['cast']=split
    # Actual documented materials, not illustrations that resemble the performance.
    media('parma-trouvere-2018',
        item('photos','რობერტ უილსონის ოფიციალური ფოტოგალერეა','Robert Wilson’s official photo gallery','Galleria ufficiale di Robert Wilson','https://robertwilson.com/the-troubadour','© Lucie Jansch'),
        item('photos','კულისების ფოტოგალერეა','Behind-the-scenes photographs','Fotografie dietro le quinte','https://www.chiesi.com/it/media-hub/news/dietro-le-quinte-de-le-trouvere.html','Chiesi · © Lucie Jansch'),
        item('programme','თეატრის ისტორიული პროგრამა','Historical theatre programme','Programma storico del teatro','https://old.teatroregioparma.it/en/spettacolo/le-trouvere-2/','Teatro Regio di Parma'))
    media('bologna-trovatore-2019',item('programme','დადგმის ოფიციალური აღწერა (პარმის ფოტოებით)','Director’s production archive (Parma photos)','Archivio della regia (foto di Parma)','https://robertwilson.com/the-troubadour','Robert Wilson · © Lucie Jansch (Parma, 2018)'))
    media('parma-faust-2007',item('photos','თეატრის ისტორიული ფოტოები და პროგრამა','Theatre archive photographs and programme','Fotografie e programma d’archivio','https://old.teatroregioparma.it/en/spettacolo/la-damnation-de-faust-2/','Teatro Regio di Parma'))
    media('madrid-fiery-angel-2022',item('programme','ორიგინალი პროგრამა · PDF','Original programme · PDF','Programma di sala originale · PDF','https://www.teatroreal.es/sites/default/files/2022-03/ProgramaAngelFuego.pdf','Teatro Real · Temporada 2021–2022'))
    media('barcelona-rigoletto-2021',item('photos','ნინოსა და მარკუს ბრუკის სცენური ფოტო','Stage photograph of Nino and Markus Brück','Foto di scena di Nino e Markus Brück','https://www.operaactual.com/critica/saimir-pirgu-sobresale-en-el-segundo-rigoletto-liceista/','© Gran Teatre del Liceu / David Ruano'))
    media('liege-rusalka-2024',
        item('photos','სცენური ფოტოები და რეცენზია','Stage photographs and review','Fotografie di scena e recensione','https://www.olyrix.com/articles/production/7344/rusalka-dvorak-opera-royal-wallonie-liege-27-janvier-2024-article-critique-compte-rendu-entree-repertoire-bisanti-gaitanou-chisholm-santucci-corder-straker-winters-rositskiy-kurucova-stavinsky-surguladze-rajnis-wu-kankova-hebelkova-janelidze-marev','© ORW-Liège'),
        item('programme','თეატრის ოფიციალური პროგრამა','Official theatre programme','Programma ufficiale del teatro','https://www.operaliege.be/en/events/rusalka-2024/','Opéra Royal de Wallonie-Liège'))
    media('hong-kong-aida-2025',item('programme','ოპერის ოფიციალური პრესრელიზი · PDF','Opera’s official press release · PDF','Comunicato stampa ufficiale · PDF','https://www.operahongkong.org/wp-content/uploads/2025/09/A%C3%AFda-Press-Release_ENG.pdf','Opera Hong Kong'),item('programme','ღონისძიების ოფიციალური გვერდი','Official event page','Pagina ufficiale dell’evento','https://operahongkong.org/aida/','Opera Hong Kong'))
    media('rome-moise-2010',item('programme','თეატრის ისტორიული არქივი','Historical theatre archive','Archivio storico del teatro','https://archiviostorico.operaroma.it/edizione_opera/moise-et-pharaon-2010-11/','Teatro dell’Opera di Roma'))
    media('verona-nabucco-2017',item('cover','ჩანაწერის ორიგინალი გამოცემის ყდა','Original recording edition cover','Copertina dell’edizione originale','https://www.naxos.com/CatalogueDetail/?id=BAC148','Bel Air Classiques / Naxos'))
    media('monaco-requiem-2020',item('photos','კონცერტის სოლისტების ოფიციალური გვერდი','Official soloists’ photographs','Fotografie ufficiali dei solisti','https://opmc.mc/concert/la-vie-eternelle/','Orchestre Philharmonique de Monte-Carlo'),item('photos','კონცერტის ჯგუფური ფოტო და რეცენზია','Concert group photograph and review','Foto di gruppo e recensione','https://resonances-lyriques.org/requiem-de-verdi-auditorium-rainier-iii-de-monte-carlo/','© Mathilde Debarre / OPMC'))
    media('mantua-rigoletto-2010',item('programme','ფილმის წარმოების ოფიციალური ჩანაწერი','Film production archive','Archivio della produzione cinematografica','https://www.filmcomlombardia.it/produzioni/dettaglio_produzione_ajax.php?id=254','Lombardia Film Commission'))
    media('bergen-capuleti-2016',item('programme','თეატრის ოფიციალური პროგრამა','Official theatre programme','Programma ufficiale del teatro','https://bno.no/eng/performances/2016/romeo-og-julie','Bergen National Opera'))
    media('naples-luisa-2015',item('programme','საოპერო პროგრამის გამოცემა','Printed theatre programme edition','Libretto di sala','https://shop.teatrosancarlo.it/it/edizioni/28-libretto-di-sala-luisa-miller.html','Teatro di San Carlo'))
    media('beit-mery-norma-2015',item('poster','ფესტივალის აფიშა და პროგრამა','Festival poster and programme','Locandina e programma del festival','https://ihjoz.com/events/731','Al Bustan International Festival'))
    media('beirut-requiem-2013',item('programme','ფესტივალის ისტორიული რეპერტუარი · PDF','Historical festival repertoire · PDF','Repertorio storico del festival · PDF','https://albustanfestival.com/wp-cms/wp-content/uploads/2012/09/Al-Bustan-Festival-Repertoire-2017.pdf#page=92','Al Bustan Festival'))
    for id in ['wellington-carmen-2017','auckland-carmen-2017','christchurch-carmen-2017']:
        media(id,item('programme','ტურნეს პროგრამა და თარიღები','Tour programme and dates','Programma e date della tournée','https://www.theatreview.org.nz/production/carmen-2/','Theatreview / New Zealand Opera'))
    media('auckland-carmen-2017',item('photos','ტურნეს დოკუმენტური ფოტო · PDF','Tour production photograph · PDF','Fotografia della tournée · PDF','https://dmmfoundation.org.nz/wp-content/uploads/2017/12/Rhapsody_Summer_2017_web.pdf#page=2','Dame Malvina Major Foundation · Rhapsody, summer 2017'))
    media('san-diego-carmen-2011',item('programme','თეატრის სეზონის ოფიციალური არქივი','Official season archive','Archivio ufficiale della stagione','https://www.sdopera.org/about/performance-history/2010-11-season/','San Diego Opera'))
    media('carnegie-tribute-2018',item('programme','კარნეგი ჰოლის კონცერტის ორიგინალი პროგრამა · PDF','Original Carnegie Hall concert programme · PDF','Programma originale del concerto alla Carnegie Hall · PDF','https://en.asafound.org/data/documents/04-22-Hvorostovsky-Tribute-The-Program.pdf','Talents of the World / ASA Foundation'))
    for x in projects:
        if 'media' not in x:x['media']=[]
        assert all(urlparse(a['url']).scheme=='https' for a in x['media'])
