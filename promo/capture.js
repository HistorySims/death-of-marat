// Captures gameplay screenshots for the trailer and thumbnails by playing the real game.
//   node promo/capture.js      -> promo/shots/*.jpg (1920x1080 layout at 2x, so 3840x2160, for zooms and close-ups)
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.join(__dirname, '..');
const OUT = path.join(__dirname, 'shots');
const ANSWERS = {
  who:   "Charlotte Corday, 24, from Caen. She acted alone. I found no accomplices: she bought the knife, paid her coach fare and found her own way to Marat's door.",
  what:  "She got into Marat's rooms with a false promise of traitors' names, and stabbed him in his medicinal bath with a kitchen knife bought that morning.",
  where: "No. 30, rue des Cordeliers. The knife came from a cutler at the Palais-Royal. The plan was made in Caen, by her alone.",
  when:  "About seven in the evening, Saturday 13 July 1793. She says she decided after the arrests of 31 May and 2 June.",
  why:   "She believed Marat was leading France into civil war and that his death would bring peace. Her Address, her letters and her answers all say so."
};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(ROOT, 'index.html'));
  await p.waitForTimeout(1200);
  const ev = (fn, arg) => p.evaluate(fn, arg);
  const shot = async (name, wait = 900) => { await p.waitForTimeout(wait); await p.screenshot({ path: path.join(OUT, name + '.jpg'), type: 'jpeg', quality: 90 }); console.log(name); };
  const scene = async (id, panX) => { await ev(id => loadScene(id), id); await p.waitForTimeout(1000); if (panX !== undefined) await ev(x => setPan(x, false), panX); };
  const open = ids => ev(ids => { for (const id of ids) { openCard(id); closeCard(); } }, ids);
  await ev(() => closeEnding());

  // Act I: the Committee lays out its case
  await scene('committee_day');
  await open(['gendarme_door', 'maubert', 'commission', 'gaspard', 'knife', 'corday_papers', 'address_french', 'decree_june', 'map_france']);
  await ev(() => openCard('fouquier'));
  await shot('01_fouquier_case');
  await ev(() => closeCard());

  // Marat's rooms
  await scene('marat_rooms', -250);
  await open(['portiere', 'water_carrier', 'laurent_bas', 'simonne', 'bath', 'heads_issue', 'september_circular', 'commissioner', 'police_report']);
  await ev(() => openCard('last_list'));
  await shot('02_last_list');
  await ev(() => closeCard());

  // The Convention: Maubert announces "your" findings
  await scene('convention');
  await open(['maubert_rostrum', 'decree_perret', 'duperret', 'fauchet', 'marie_moulin', 'chauveau']);

  // The map, with news waiting and the road to Normandy still locked
  await scene('paris_map', -300);
  await shot('03_map');

  // Back to Simonne, who now has something new to say
  await scene('marat_rooms', -250);
  await ev(() => openCard('simonne'));
  await shot('04_simonne_new');
  await ev(() => closeCard());

  // Palais-Royal, Committee (pass and post horses), Vernon, the Abbaye
  await scene('palais_royal');
  await open(['cutler', 'cab_driver', 'hostess', 'louise', 'agathe', 'nanette']);
  await scene('abbaye');
  await open(['abbaye_jailer', 'register', 'mouton']);
  await scene('committee_day');
  await open(['gaspard', 'barbaroux_letter', 'corday_trunk']);
  await scene('vernon');
  await open(['coachman', 'hippolyte', 'gunner', 'jb_hue', 'caen_letters', 'proclamation', 'muster_roll']);
  await scene('abbaye', -900);
  await open(['abbaye_jailer', 'gendarme_cell']);
  await ev(() => openCard('corday'));
  await shot('05_corday');
  await ev(() => closeCard());
  await open(['letter_barbaroux', 'letter_father', 'portrait_request']);

  // The funeral and the Committee by night
  await scene('cordeliers_night');
  await open(['bier', 'bath_display', 'david', 'margot', 'maubert_funeral', 'gaspard_funeral']);
  await scene('committee_night', -500);
  await open(['gaspard_night', 'the_list', 'fouquier_note', 'witness_statement', 'stove', 'warrants']);
  await ev(() => openCard('prewritten_report'));
  await shot('06_report_written');
  await ev(() => closeCard());

  // The student's report in the dossier
  await ev(a => { for (const k of Object.keys(a)) updateReport(k, a[k]); syncReportFields(); switchTab('report'); }, ANSWERS);
  await shot('07_dossier_report', 600);

  // The Committee's question
  await ev(() => { fileReport(); beginEnding(); });
  await shot('08_verdict', 2600);

  // The review screen, with what each clue showed
  await ev(() => { chooseVerdict('no'); });
  await p.waitForTimeout(400);
  await ev(() => { showOutcomePage(); goToEpilogue(); });
  await p.waitForTimeout(2600);
  await ev(() => { showHistoryPage(); showReviewPage(); const h = [...document.querySelectorAll('#ending-inner .end-head')].find(e => /Uncovered/.test(e.textContent)); if (h) document.getElementById('ending-card').scrollTop = h.offsetTop - 40; });
  await shot('09_review', 500);

  // How much is in the game, for the promo copy
  const counts = await ev(() => {
    let hs = 0, topics = 0, clues = 0, people = 0;
    for (const s of Object.values(GAME_DATA.scenes)) for (const h of s.hotspots) {
      if (h.type === 'navigation' || h.dev) continue; hs++; if (h.type === 'dialogue') people++;
      const t = (h.content && h.content.topics) || []; topics += t.length;
    }
    return { hotspots: hs, topics, conversations: people, clues: allClueIds().length };
  });
  console.log(JSON.stringify(counts));
  await b.close();
})();
