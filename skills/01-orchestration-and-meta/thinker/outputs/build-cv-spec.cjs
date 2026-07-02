/* Technical Specification generator — Portfolio → Academic CV transformation */
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType,
  ShadingType, TableOfContents, PageNumber, Header, Footer,
} = require('docx');

const NAVY = '1E3557';
const GOLD = '9B7D3A';
const INK = '1A1714';
const GREY = '8A857D';
const RULE = 'CCCCCC';

// ---- helpers ---------------------------------------------------------------
const H1 = (text) =>
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(text)] });
const H2 = (text) =>
  new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });
const P = (text, opts = {}) =>
  new Paragraph({ spacing: { after: 120 }, ...opts, children: [new TextRun({ text, ...opts.run })] });
const bullet = (text, level = 0) =>
  new Paragraph({ numbering: { reference: 'bullets', level }, spacing: { after: 60 },
    children: typeof text === 'string' ? [new TextRun(text)] : text });
const runs = (...r) => r.map((x) => (typeof x === 'string' ? new TextRun(x) : new TextRun(x)));

const border = { style: BorderStyle.SINGLE, size: 1, color: RULE };
const borders = { top: border, bottom: border, left: border, right: border };

function table(headers, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const headerRow = new TableRow({
    tableHeader: true,
    children: headers.map((h, i) =>
      new TableCell({
        borders, width: { size: widths[i], type: WidthType.DXA },
        shading: { fill: 'EDE9E1', type: ShadingType.CLEAR },
        margins: { top: 80, bottom: 80, left: 120, right: 120 },
        children: [new Paragraph({ children: [new TextRun({ text: h, bold: true, color: NAVY })] })],
      })),
  });
  const bodyRows = rows.map((cells) =>
    new TableRow({
      children: cells.map((c, i) =>
        new TableCell({
          borders, width: { size: widths[i], type: WidthType.DXA },
          margins: { top: 80, bottom: 80, left: 120, right: 120 },
          children: [new Paragraph({ children: [new TextRun(String(c))] })],
        })),
    }));
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: [headerRow, ...bodyRows] });
}

// ---- document --------------------------------------------------------------
const doc = new Document({
  creator: 'Thinker',
  title: 'Technical Specification — Academic CV Transformation',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal',
        run: { size: 48, bold: true, color: NAVY, font: 'Georgia' },
        paragraph: { spacing: { after: 80 } } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 30, bold: true, color: NAVY, font: 'Georgia' },
        paragraph: { spacing: { before: 320, after: 160 }, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: GOLD, space: 4 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 24, bold: true, color: INK, font: 'Georgia' },
        paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: 'bullets', levels: [
        { level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 540, hanging: 280 } } } },
        { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 1080, hanging: 280 } } } },
      ] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({
      alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: 'Academic CV Transformation — Technical Specification', color: GREY, size: 16 })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: 'Page ', color: GREY, size: 16 }), new TextRun({ children: [PageNumber.CURRENT], color: GREY, size: 16 })] })] }) },
    children: [
      new Paragraph({ style: 'Title', children: [new TextRun('Technical Specification')] }),
      new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: 'Transforming the Personal Web App into a Formal Academic Curriculum Vitae', size: 26, color: INK, italics: true, font: 'Georgia' })] }),
      new Paragraph({ spacing: { after: 240 }, children: [
        new TextRun({ text: 'Version 1.0', color: GREY, size: 18 }),
        new TextRun({ text: '   ·   ', color: GREY, size: 18 }),
        new TextRun({ text: '15 June 2026', color: GREY, size: 18 }),
        new TextRun({ text: '   ·   ', color: GREY, size: 18 }),
        new TextRun({ text: 'Subject: Asadbek Xodjayev', color: GREY, size: 18 }),
        new TextRun({ text: '   ·   ', color: GREY, size: 18 }),
        new TextRun({ text: 'Status: Awaiting approval', color: GOLD, size: 18, bold: true }),
      ] }),

      new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-1' }),
      new Paragraph({ pageBreakBefore: true, children: [] }),

      // 1. Overview
      H1('1. Overview'),
      P('This project re-genres an existing, well-built single-page React/Vite web application from a creative developer portfolio into a formal, single-column academic Curriculum Vitae. The problem: the current site reads as a marketing portfolio (full-viewport hero, flowery project prose), which is the wrong register for graduate-school admissions committees and academic referees. The solution: restructure the same content into conventional academic-CV sections and ordering, rewrite the prose into a terse factual register, and add a print-perfect downloadable PDF — while preserving the distinctive serif/paper visual identity, trilingual support, and accessibility.'),

      // 2. Problem & Users
      H1('2. Problem & Users'),
      H2('Problem'),
      bullet('The current site is structured to impress as a portfolio, not to document credentials as a CV. Hero occupies a full viewport; the 35 projects use evocative marketing copy (e.g. "A black-magic rite forged in WebGL") unsuitable for an academic audience.'),
      bullet('There is no print/PDF artifact — admissions portals and referees routinely need a downloadable CV.'),
      bullet('Section order (About → Academic → Skills → Work → Timeline) does not follow CV convention, which leads with Education.'),
      H2('Primary users'),
      bullet('Graduate admissions committees (MSc/PhD, CS/AI) scanning for Education, GPA, research interests, and evidence of research-grade work.'),
      bullet('Academic referees and faculty who need a concise, formal record to support recommendations.'),
      bullet('Prospective employers/recruiters who want a scannable, downloadable CV.'),
      H2('Why now'),
      P('The subject is actively preparing graduate-school applications (target graduation May 2027). A CV-format presentation is the expected primary artifact for that process.'),

      // 3. Goals & Non-Goals
      H1('3. Goals & Non-Goals'),
      H2('Goals'),
      bullet('Reorder and relabel content into academic-CV sections: Header → Education → Research Interests → Technical Skills → Selected Projects → Experience → Honors & References → Contact.'),
      bullet('Collapse the full-viewport hero into a compact CV masthead (name, target degree, one-line summary, single contact/links row).'),
      bullet('Rewrite all project descriptions into terse, factual one-liners; curate to ~10–12 selected projects grouped by domain (AI/ML · Interactive/WebGL · Production Web).'),
      bullet('Ship a print-perfect "Download CV" path via an @media print stylesheet + window.print().'),
      bullet('Preserve the existing palette, serif typography, trilingual i18n (EN/RU/UZ), and meet WCAG 2.2 AA.'),
      H2('Non-goals (v-next)'),
      bullet('No publications/conference section yet (none exist); leave a structured placeholder pattern only if trivial.'),
      bullet('No CMS or backend; content stays in static data + locale files.'),
      bullet('No server-side PDF rendering; the browser print path is the PDF source of truth.'),
      bullet('No new visual identity / redesign of the color-and-type system.'),
      bullet('Retain (but hide from the CV view) the full 35-project dataset for possible later "full portfolio" toggle.'),

      // 4. Scope
      H1('4. Scope'),
      H2('v0 / MVP'),
      bullet('New section order and CV labels across all three locales.'),
      bullet('CV masthead replacing the hero.'),
      bullet('Education-first layout with degree, double major, GPA 3.52/4.0, credits, expected graduation, and grouped coursework.'),
      bullet('Research Interests as a compact labelled list.'),
      bullet('Technical Skills as grouped tag rows (levels de-emphasised; CVs list competencies, not percentages).'),
      bullet('Selected Projects: ~10–12 curated entries, grouped by domain, each a single factual line with tech tags and a link.'),
      bullet('Experience/Timeline kept, tightened to reverse-chronological factual entries.'),
      bullet('References section built from existing recommendation data (with "View Letter" PDF link).'),
      bullet('Print stylesheet + Download CV button.'),
      H2('Later (v-next)'),
      bullet('"View full portfolio" expansion to surface all 35 projects.'),
      bullet('Publications/awards sections when content exists.'),
      bullet('Per-locale generated static PDF if pixel-perfection is later required.'),

      // 5. Core mechanic & approach
      H1('5. Core Mechanic & Approach'),
      P('The essential transformation is a re-genre, not a re-skin: the same data, re-sequenced and re-toned to read as a formal document. Concrete approach:'),
      H2('Content layer'),
      bullet('Mark a curated subset of PROJECTS with a "selected: true" flag and a "domain" field (ai_ml | interactive | production) in src/data/content.ts. The CV view renders only selected, grouped by domain.'),
      bullet('Replace each selected project’s long descKey copy with a terse factual variant (new keys, e.g. work.cv.<id>) across en/ru/uz. Keep original keys for the v-next full view.'),
      bullet('De-emphasise numeric skill levels; render skills as competency tags grouped by category (data already grouped).'),
      H2('Layout layer'),
      bullet('Reorder components in App.tsx to CV sequence; rename section labels in locales to CV vocabulary.'),
      bullet('Replace Hero with a Masthead component: name, target degree line, one-sentence profile, and a single inline contact row (email · location · GitHub · LinkedIn).'),
      bullet('Keep the existing CSS token system; add a CV-document max-width (~820px) and tighter vertical rhythm for document density.'),
      H2('Print layer'),
      bullet('Add an @media print block: hide nav/language switcher/animations/decorative rules, force black-on-white, set @page { size: A4; margin: 18mm }, avoid page breaks inside entries (break-inside: avoid), expand any paginated project list to full.'),
      bullet('Add a "Download CV" button (in masthead + nav) calling window.print(); disable Motion via MotionConfig reducedMotion and a print-time no-animation guard.'),
      H2('Motion'),
      bullet('Retain subtle on-scroll reveals for screen, but ensure they are no-ops under print and prefers-reduced-motion.'),

      // 6. Architecture
      H1('6. Architecture'),
      P('No stack change. React 18 + Vite + TypeScript SPA, i18next (EN/RU/UZ), Motion for animation, Zustand for UI state. Single source of content in src/data + public/locales.'),
      H2('Components (after change)'),
      table(['Component', 'Role in CV', 'Change'],
        [
          ['Nav', 'Sticky section nav + language + Download CV', 'Relabel; add Download CV button'],
          ['Masthead (was Hero)', 'CV header block', 'Rewrite: name, degree target, profile line, contact row'],
          ['Education (was Academic)', 'Education-first block', 'Promote to first section; tighten'],
          ['ResearchInterests', 'Labelled interest list', 'Split out / relabel'],
          ['Skills', 'Grouped competency tags', 'De-emphasise % levels'],
          ['Projects', 'Selected projects, grouped', 'Curate ~10–12; factual copy; group by domain'],
          ['Experience (was Timeline)', 'Reverse-chron entries', 'Tighten copy'],
          ['References (was Recommendations)', 'Referee entries + letter links', 'Relabel to References'],
          ['Contact / Footer', 'Contact + credits', 'Minor'],
        ],
        [2600, 4200, 2560]),
      H2('Data model additions'),
      table(['Field', 'Type', 'Purpose'],
        [
          ['Project.selected', 'boolean', 'Include in CV view'],
          ['Project.domain', "'ai_ml' | 'interactive' | 'production'", 'Grouping in CV'],
          ['work.cv.<id> (locale)', 'string', 'Terse factual description'],
        ],
        [2600, 3600, 3160]),

      // 7. User flows
      H1('7. User Flows'),
      H2('Happy path — reviewer on screen'),
      bullet('Lands on masthead → sees name, target degree, one-line profile, contact row, Download CV button.'),
      bullet('Scrolls Education → Research Interests → Skills → Selected Projects (grouped) → Experience → References → Contact.'),
      bullet('Optionally switches language (EN/RU/UZ); all CV labels and copy update.'),
      H2('Download path'),
      bullet('Clicks Download CV → window.print() → print dialog with clean A4 black-on-white layout → Save as PDF.'),
      H2('Edge cases'),
      bullet('prefers-reduced-motion: all reveals become instant.'),
      bullet('Narrow mobile: single column already; masthead contact row wraps; tables/grids collapse.'),
      bullet('Print from any scroll position renders the full document, not the current viewport.'),

      // 8. Acceptance criteria
      H1('8. Acceptance Criteria'),
      bullet('Sections render in CV order with CV labels in all three locales.'),
      bullet('Masthead shows name, target degree, one-line profile, and a single contact/links row; no full-viewport hero remains.'),
      bullet('Education appears first after the masthead, showing degree, double major, GPA, credits, expected graduation, and grouped coursework.'),
      bullet('Exactly the curated selected projects appear, grouped by domain, each with a one-line factual description, tech tags, and a working link.'),
      bullet('No marketing-tone phrasing remains in any CV-visible project copy.'),
      bullet('A "Download CV" button triggers window.print(); the printed output is black-on-white A4, hides nav/lang/decoration, and breaks cleanly between entries.'),
      bullet('App builds (tsc + vite build) with no type errors; npm run dev serves the CV.'),
      bullet('No console errors; keyboard navigation and focus states intact; contrast ≥ WCAG 2.2 AA.'),
      bullet('All three language files contain every new key (no missing-key fallbacks).'),

      // 9. Testing & safety
      H1('9. Testing & Safety'),
      bullet('Build verification: tsc + vite build clean; npm run dev manual pass.'),
      bullet('a11y-audit skill: WCAG 2.2 AA scan (contrast, landmarks, focus, heading order) on screen and print.'),
      bullet('Print verification: render to PDF via browser; confirm A4, margins, no clipped content, clean breaks.'),
      bullet('Locale completeness check: every new key present in en/ru/uz; no interpolation gaps.'),
      bullet('code-review then verify skills before sign-off.'),
      bullet('Content safety: factual claims (GPA, grades, dates) preserved exactly from existing data; no fabricated publications or honors.'),

      // 10. Risks
      H1('10. Risks, Assumptions & Open Questions'),
      H2('Assumptions'),
      bullet('Existing factual data (GPA 3.52, coursework grades, May 2027 graduation, recommendation letter) is accurate and current.'),
      bullet('The serif/paper identity should be preserved (confirmed in convergence).'),
      bullet('Trilingual support must remain (EN/RU/UZ).'),
      H2('Risks & mitigations'),
      bullet('Marketing copy lingering in untouched keys → mitigation: CV view reads only new work.cv.* keys; audit grep before sign-off.'),
      bullet('Print CSS regressions across browsers → mitigation: test Chrome print-to-PDF as canonical; keep print rules conservative.'),
      bullet('Locale drift (missing keys) → mitigation: automated key-parity check across the three JSON files.'),
      H2('Open questions'),
      bullet('Final curated project list (~10–12) — proposed set in Milestones; subject can adjust during build.'),
      bullet('Whether to keep numeric skill levels as a faint visual or drop entirely (recommend drop for CV register).'),

      // 11. Milestones
      H1('11. Milestones'),
      P('Build order for v0 (sequence, not dates):'),
      new Paragraph({ numbering: { reference: undefined }, children: [] }),
      ...[
        'Data: add selected/domain flags; choose curated set; add work.cv.* keys (EN), then RU/UZ.',
        'Locales: relabel nav + section headings to CV vocabulary across all three files; add masthead/profile copy.',
        'Masthead: replace Hero with compact CV header + Download CV button.',
        'Reorder App.tsx to CV sequence; promote Education first; split Research Interests.',
        'Projects: render selected, grouped by domain, factual one-liners.',
        'Skills/Experience/References: tighten to CV register; relabel Recommendations → References.',
        'CSS: document max-width + tighter rhythm; @media print stylesheet; print no-animation guard.',
        'Verify: build, a11y-audit, print-to-PDF check, locale parity, code-review → verify.',
      ].map((t, i) => new Paragraph({ spacing: { after: 60 },
        children: [new TextRun({ text: `${i + 1}. `, bold: true, color: NAVY }), new TextRun(t)] })),

      new Paragraph({ spacing: { before: 240 }, border: { top: { style: BorderStyle.SINGLE, size: 6, color: GOLD, space: 6 } },
        children: [new TextRun({ text: 'Proposed curated project set (subject to adjustment): ', bold: true, color: NAVY })] }),
      bullet('AI/ML: Chess AI (PyTorch + minimax), FACESCAN (real-time CV terminal), Digit Predictor (CNN/MNIST), Real-Estate Predictor (scikit-learn).'),
      bullet('Interactive / WebGL: VOID, COSMIC, AETERNUM (GLSL shader experiences), AppGraph (architecture visualiser).'),
      bullet('Production Web: CargoLink (B2B freight marketplace), Sarbon Logistics, Splay TV (smart-TV streaming).'),
    ],
  }],
});

const out = path.join(__dirname, 'TechSpec-Academic-CV-Transformation.docx');
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(out, buf); console.log('WROTE', out); });
