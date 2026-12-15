import {
  ArrowDown, ArrowDownToLine, ArrowRight, ArrowUpRight, Camera, Cloud,
  Crosshair, FileText, History, ScanLine, Smartphone, UserRoundCheck,
} from "lucide-react";
import { Brand } from "./brand";
import { Walkthrough } from "./walkthrough";
import { cloud } from "../cloud";

const repository = "https://github.com/GauravSRC/accessproof";
const proposal = "/downloads/AccessProof_Proposal";
const site = process.env.NEXT_PUBLIC_SITE_URL;
export const metadata = site && URL.canParse(site) ? { alternates: { canonical: new URL("/", site) } } : {};
const workflow = [
  {
    Icon: Camera, title: "Register the view",
    text: "Photograph an entrance or short passage. Draw the inspection area on the reference image.",
  },
  {
    Icon: Crosshair, title: "Match the angle",
    text: "Line up the live view with the reference. Confirm the area and retake blurry, dark or unsteady shots.",
  },
  {
    Icon: ScanLine, title: "Check the scene",
    text: "Look for chairs and bicycles locally. Group repeated sightings within one scan for review.",
  },
  {
    Icon: History, title: "Review and compare",
    text: "Confirm or correct the finding, add other observations by hand and save the visit for comparison.",
  },
];

export default function Home() {
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="top">
        <div className="wrap">
          <Brand/>
          <nav aria-label="Main">
            <a href="#workflow">How it works</a>
            <a href="#research">Research</a>
            <a href="#pilot">Pilot plan</a>
            <a className="outline" href="#downloads">Downloads <ArrowDownToLine size={17} aria-hidden="true"/></a>
          </nav>
        </div>
      </header>
      <main id="main">
        <section className="wrap split hero" aria-labelledby="title">
          <div>
            <p className="eyebrow">Offline AI for Android</p>
            <h1 id="title">Same place.<br/><em>What changed?</em></h1>
            <p className="lede">AccessProof helps campus teams inspect the same entrance on every visit. Match the camera angle, spot possible obstructions and compare evidence, even offline.</p>
            <div className="links">
              <a className="button" href={proposal + ".pdf"}><FileText size={20} aria-hidden="true"/> Read proposal <span>PDF</span></a>
              <a className="arrow" href="#workflow">How it works <ArrowDown size={19} aria-hidden="true"/></a>
            </div>
          </div>
          <Walkthrough/>
        </section>

        <section className="wrap problem split" aria-labelledby="problem">
          <div>
            <p className="eyebrow">The problem</p>
            <h2 id="problem">A photo can miss <br/>half the story.</h2>
          </div>
          <div className="copy">
            <p>Yesterday’s ramp photo shows the entrance. Today’s starts halfway up. Did someone move a chair onto the approach, or did the first photo miss it?</p>
            <p>Facilities staff and accessibility volunteers need a consistent view and a way to record uncertainty. The illustrated library visits above show three possible responses. They use drawings, with no live inference.</p>
          </div>
        </section>

        <section id="workflow" className="workflow band" aria-labelledby="steps">
          <div className="wrap">
            <p className="eyebrow">How it works</p>
            <h2 id="steps">From first visit to follow-up.</h2>
            <ol className="steps">
              {workflow.map(({ Icon, title, text }, i) =>
                <li key={title}>
                  <div><Icon aria-hidden="true" size={32} strokeWidth={1.6}/><span className="micro">0{i+1}</span></div>
                  <h3>{title}</h3>
                  <p>{text}</p>
                </li>
              )}
            </ol>
            <p className="note"><UserRoundCheck size={26} aria-hidden="true"/>A human reviews every finding. A missed object never proves that a route is usable. AccessProof cannot certify accessibility, measure physical clearance or provide navigation.</p>
          </div>
        </section>

        <section id="architecture" className="wrap split band" aria-labelledby="design">
          <div>
            <p className="eyebrow">Architecture</p>
            <h2 id="design">Built around <br/>the phone.</h2>
            <p className="summary">The Android design keeps inspections on the device. An account is only needed to share reviewed records with a team.</p>
          </div>
          <div className="flow">
            <div>
              <h3><Smartphone aria-hidden="true"/> On the device</h3>
              <p>CameraX feeds the capture checks and a bundled detector. Room stores the checkpoint and review history alongside app-managed evidence files.</p>
            </div>
            <span aria-hidden="true"><ArrowDown size={23}/></span>
            <div>
              <h3><Cloud aria-hidden="true"/> Optional team review</h3>
              <p>After workspace selection, reviewed visits can sync to Supabase for authenticated review in a Next.js console. Evidence belongs in private storage.</p>
              {cloud && <a className="arrow" href="/review">Open team review <ArrowRight aria-hidden="true" size={18}/></a>}
            </div>
          </div>
        </section>

        <section id="research" className="research band" aria-labelledby="prior">
          <div className="wrap split">
            <div>
              <p className="eyebrow">Research</p>
              <h2 id="prior">What can repeat visits tell us?</h2>
              <p className="summary">Earlier work connects smartphone imagery with accessibility mapping. We want to test whether guided retakes and grouped observations help reviewers compare the same checkpoint over time.</p>
            </div>
            <div className="references">
              <a href="https://pubmed.ncbi.nlm.nih.gov/39533904/">
                <div><strong>Morra et al. · 2024</strong><p>Sidewalk mapping using smartphone images and visual AI</p></div>
                <ArrowUpRight aria-hidden="true"/>
              </a>
              <a href="https://www.iqgeo.com/products/netlux-ai">
                <div><strong>IQGeo · NetLux AI</strong><p>A vendor example of photo-based field inspection for utilities and telecoms</p></div>
                <ArrowUpRight aria-hidden="true"/>
              </a>
              <a href="https://developers.google.com/edge/mediapipe/solutions/vision/object_detector">
                <div><strong>Google AI Edge · MediaPipe</strong><p>Documentation on locating supported objects in images and video</p></div>
                <ArrowUpRight aria-hidden="true"/>
              </a>
            </div>
          </div>
        </section>

        <section className="wrap band" id="pilot" aria-labelledby="plan">
          <p className="eyebrow">Proposed pilot</p>
          <h2 id="plan">8 checkpoints. 80 short clips.</h2>
          <div className="split pilot">
            <div className="copy">
              <p>We plan to compare ordinary photos and a checklist, detection on a fixed schedule, and guided capture with temporal grouping. Each checkpoint contributes ten clips. Whole checkpoints and sessions stay together.</p>
              <p>We’ll count usable records, retakes, missed candidates, false alarms and duplicates. We’ll also time inspections and reviews and track memory, heat and battery use.</p>
            </div>
            <figure className="allocation">
              <figcaption>Planned allocation by checkpoint</figcaption>
              <div aria-hidden="true" className="bars">
                {Array.from({ length: 8 }, (_, i) => <span key={i}/>)}
              </div>
              <ul>
                <li>Development <strong>4 sites · 40 clips</strong></li>
                <li>Tuning <strong>2 sites · 20 clips</strong></li>
                <li>Held-out evaluation <strong>2 sites · 20 clips</strong></li>
              </ul>
            </figure>
          </div>
          <p className="status"><strong>Prototype status</strong> This site demonstrates the proposed workflow. Field accuracy and phone performance remain unmeasured. The pilot targets p95 frame-to-feedback latency of 1 second or less, retake guidance within 500 ms of the first analysable problem frame and a 15-minute sustained test.</p>
        </section>

        <section className="band downloads" id="downloads" aria-labelledby="proposal">
          <div className="wrap split">
            <div>
              <p className="eyebrow">Downloads</p>
              <h2 id="proposal">AccessProof proposal</h2>
              <p>Offline AI for Repeatable Access Inspections</p>
              <a className="arrow" href={repository}>Explore the repository <ArrowUpRight size={19} aria-hidden="true"/></a>
            </div>
            <div className="formats">
              <a href={proposal + ".pdf"} download><FileText aria-hidden="true"/> Download PDF <ArrowDownToLine aria-hidden="true"/></a>
              <a href={proposal + ".docx"} download><FileText aria-hidden="true"/> Download DOCX <ArrowDownToLine aria-hidden="true"/></a>
            </div>
          </div>
        </section>
      </main>
      <footer className="wrap">
        <Brand/>
        <p>Team outlier <span>·</span> IIT (BHU) Varanasi<br/>iQOO Builders Cup India Edition <span>·</span> Open Innovation</p>
        <a className="arrow" href="#main">Back to top <ArrowRight className="up" size={18} aria-hidden="true"/></a>
      </footer>
    </>
  );
}
