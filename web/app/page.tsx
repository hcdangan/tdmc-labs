import Link from "next/link";

const MENU = [
  {
    href: "/upload",
    icon: "🗂",
    title: "Upload file",
    description:
      "Scan or export a CSV, PDF, PNG, JPG or BMP result and review every extracted field against the source.",
  },
  {
    href: "/freeform",
    icon: "📝",
    title: "Freeform text",
    description:
      "Paste doctor's notes or a patient journal entry and extract structured values with source citations.",
  },
];

export default function HomePage() {
  return (
    <>
      <section className="hero">
        <div className="container">
          <h1>CareTech Digital Laboratory Document Scanner</h1>
          <p>
            Turn laboratory documents and clinical notes into structured,
            FHIR-ready data with source traceability and an accuracy judge —
            before anything reaches CareSpan.
          </p>
        </div>
      </section>

      <div className="container">
        <div className="menu-grid">
          {MENU.map((item) => (
            <Link key={item.href} href={item.href} className="menu-card">
              <div className="menu-card__icon" aria-hidden>
                {item.icon}
              </div>
              <h2>{item.title}</h2>
              <p>{item.description}</p>
            </Link>
          ))}
        </div>
      </div>
    </>
  );
}
