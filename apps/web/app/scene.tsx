/** Original synthetic illustration. All states use the same projection. */
export function Scene({ state }: { state: "reference" | "chair" | "dark" }) {
  return (
    <svg viewBox="0 0 640 440" role="img" aria-labelledby="scene-title" className="scene">
      <title id="scene-title">{"Illustrated library ramp with an outlined inspection area. " + (
        state === "chair" ? "An orange chair sits inside the marked area." :
        state === "dark" ? "The view is too dark to assess." :
        "No chair or bicycle is shown."
      )}</title>
      <defs>
        <linearGradient id="glass" x2=".85" y2="1">
          <stop stopColor="#163c42"/><stop offset="1" stopColor="#5d8d86"/>
        </linearGradient>
        <linearGradient id="walk" x2="0" y2="1">
          <stop stopColor="#c8bfac"/><stop offset="1" stopColor="#f3e8d5"/>
        </linearGradient>
        <g id="rail" strokeLinecap="round" strokeLinejoin="round" fill="none">
          <path d="M200 187V238M172 207V290M118 248V385M89 270V453" stroke="#234850" strokeWidth="7"/>
          <path d="M201 220L89 393M201 203L89 323M200 186L89 266L72 266" stroke="#284a4d" strokeWidth="7"/>
          <path d="M200 183L89 263L72 263" stroke="#fff5de" strokeWidth="3"/>
        </g>
        <g id="plant">
          <path d="M0 0Q-57 -25 -53 -79Q-3 -56 0 0M0 0Q28 -78 64 -65Q46 -15 0 0" fill="#366d54"/>
          <path d="M0 0Q-26 -93 11 -106Q31 -60 0 0M0 0Q19 -53 54 -41Q41 -6 0 0M0 0Q-41 -53 -69 -36Q-49 -4 0 0" fill="#659156"/>
          <path d="M0 0Q-31 -39 -20 -63Q7 -22 0 0M0 0Q1 -38 28 -51Q31 -17 0 0" fill="#90ac66"/>
          <path d="M-40 -9H41L30 56H-30Z" fill="#bb6947"/>
          <path d="M-40 -9H6L3 56H-30Z" fill="#dd9466"/>
          <rect x="-44" y="-12" width="88" height="10" rx="3" fill="#e0a077"/>
        </g>
        <g id="leaf">
          <path d="M0 0Q8 -30 40 -29Q28 4 0 0" fill="#396f56"/>
          <path d="M7 -4Q-11 -20 -9 -44Q13 -34 7 -4" fill="#7b9c5a"/>
          <path d="M13 -7Q30 -24 56 -9Q37 8 13 -7" fill="#5d8751"/>
        </g>
      </defs>
      <path fill="#d1e9e5" d="M0 0H640V440H0Z"/>
      <path fill="#e6b181" d="M0 42L140 26H500L640 46V275H0Z"/>
      <path fill="#f8d6a9" d="M0 45L140 29V250L0 286ZM500 26L640 46V270L500 239Z"/>
      <path fill="#32515a" d="M0 125L107 99V221L0 261ZM531 99L640 125V261L531 221Z"/>
      <path d="M42 113V247M604 114V251" stroke="#e4bd92" strokeWidth="11"/>
      <path d="M103 23H537V235H103Z" fill="#c6825b"/>
      <path d="M135 51H504V235H135Z" fill="#f0c596"/>
      <path d="M165 68H475V235H165Z" fill="#b47552"/>
      <path d="M190 80H450V235H190Z" fill="#e7b886"/>
      <path d="M205 96H435V235H205Z" fill="#243e41"/>
      <path d="M213 104H427V228H213Z" fill="url(#glass)"/>
      <path d="M301 104H326L233 228H213V223ZM342 104H354L261 228H249ZM391 104H416L324 228H299Z" fill="#e7ffff" opacity=".13"/>
      <path d="M260 97V234M320 97V234M380 97V234M212 127H430" stroke="#253d3f" strokeWidth="7"/>
      <path d="M307 173V193M333 173V193" stroke="#f0cb88" strokeWidth="4" strokeLinecap="round"/>
      <path d="M103 16H537V63H103Z" fill="#f4c68b"/>
      <path d="M91 13H549V23H91Z" fill="#8b533f"/>
      <path d="M91 59H549L525 75H116Z" fill="#995938"/>
      <path d="M91 52H549V61H91Z" fill="#fff0c9"/>
      <text x="320" y="45" fill="#413832" textAnchor="middle" fontFamily="Arial, sans-serif" fontWeight="700" fontSize="18" letterSpacing="6">LIBRARY</text>
      <path fill="#ffdda6" d="M105 62H151V242H105ZM489 62H535V242H489Z"/>
      <path fill="#ba7550" d="M142 62H173V238H142ZM467 62H497V238H467Z"/>
      <path d="M0 235H640V440H0Z" fill="#b5ac94"/>
      {[257,290,332,386].map((y,i) =>
        <path key={y} d={"M0 " + y + "H640"} stroke="#dcd0b2" strokeWidth={8+i*4}/>)}
      <path d="M200 235H440L551 440H89Z" fill="url(#walk)"/>
      <path d="M245 235L176 440M320 235V440M395 235L464 440M191 255H449M173 289H467M150 333H490M118 390H522" stroke="#afab9a" strokeWidth="1.5" opacity=".6"/>
      <path d="M267 235L231 440M283 235L260 440" stroke="#e6ae4e" strokeWidth="10"/>
      <path d="M200 235L89 440M440 235L551 440" stroke="#fff4d8" strokeWidth="11"/>
      <path d="M0 280L93 244H152L30 374H0ZM640 280L547 244H473L620 374H640Z" fill="#6d695c" opacity=".4"/>
      <use href="#plant" transform="translate(79 208) scale(.95)"/>
      <use href="#plant" transform="translate(558 210) scale(.91)"/>
      <path d="M227 252H413L491 408H149Z" stroke="#065b53" fill="#11997c" fillOpacity=".19" strokeWidth="4" strokeLinejoin="round" strokeDasharray="11 7"/>
      {[[227,252],[413,252],[491,408],[149,408]].map(([cx,cy]) =>
        <circle key={cx} cx={cx} cy={cy} r="6" fill="#fff9ed" stroke="#075950" strokeWidth="3"/>)}
      <use href="#rail"/>
      <use href="#rail" transform="translate(640 0) scale(-1 1)"/>
      <path d="M0 8L139 40M640 0L522 32" stroke="#3e5e49" strokeWidth="8"/>
      {[[5,81,-25],[25,57,11],[58,27,28],[101,24,40],[127,31,-8],[97,0,28],[3,123,-45],[569,54,-80],[630,113,-105],[605,43,-90],[552,30,-75],[510,37,-48],[586,17,190],[622,82,-46]].map(([x,y,r]) =>
        <use key={x} href="#leaf" transform={"translate("+x+" "+y+") rotate("+r+") scale(1.25)"}/>)}
      {state === "chair" && <>
        <path d="M328 352L395 369L468 362L405 340Z" fill="#374e46" opacity=".32"/>
        <g stroke="#482f28" strokeLinecap="round" strokeWidth="7">
          <path d="M341 308L333 355M401 309L407 368M365 304L363 338M420 301L425 352M403 302L409 243M358 301L357 239"/>
        </g>
        <path d="M356 237Q384 229 416 240L411 281Q385 270 358 278Z" fill="#a34528"/>
        <path d="M352 234Q380 226 412 237L407 275Q381 266 354 274Z" fill="#ec7f3c"/>
        <path d="M331 304L366 288L425 300V309L398 323L331 313Z" fill="#9a3824"/>
        <path d="M331 304L365 287L425 299L398 315Z" fill="#fc9747"/>
        <path d="M314 218H443V383H314Z" fill="none" stroke="#623516" strokeWidth="6" opacity=".8"/>
        <path d="M314 218H443V383H314Z" fill="none" stroke="#ffc462" strokeWidth="4"/>
        <rect x="312" y="183" width="98" height="36" rx="5" fill="#ffc462"/>
        <text x="361" y="208" textAnchor="middle" fontSize="23" fontWeight="750" fill="#272826">Chair</text>
      </>}
      {state === "dark" && <>
        <path d="M0 0H640V440H0Z" fill="#0b1c32" opacity=".81"/>
        <circle cx="320" cy="220" r="31" stroke="#ffca79" strokeWidth="5" fill="none"/>
        <path d="M320 190A30 30 0 0 0 320 250Z" fill="#ffca79"/>
      </>}
      <path d="M20 51V20H51M589 20H620V51M20 389V420H51M589 420H620V389" stroke="white" strokeWidth="4" fill="none"/>
    </svg>
  );
}
