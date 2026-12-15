import { cloud } from "../../cloud";
import { Brand } from "../brand";
import { Console } from "./console";
import "./review.css";

export const metadata = { title: "Team review · AccessProof", robots: { index: false, follow: false } };

export default function Review() {
  return <>
    <header className="top"><div className="wrap">
      <Brand/><a href="/" className="arrow">Public site</a>
    </div></header>
    <main className="wrap review band">
      <p className="eyebrow">Private workspace</p>
      <h1>Team review</h1>
      {cloud ? <Console/> :
        <p className="summary">Team review is not configured on this site. You can still inspect and save visits locally on Android.</p>}
    </main>
  </>;
}
