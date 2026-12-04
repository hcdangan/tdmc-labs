"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/upload", label: "Upload file" },
  { href: "/freeform", label: "Freeform text" },
];

export default function SiteHeader() {
  const pathname = usePathname();

  return (
    <header className="site-header">
      <div className="container site-header__inner">
        <Link href="/" className="brand" prefetch>
          <Image
            src="/images/CareTechLogo.png"
            alt="CareTech Health"
            width={180}
            height={50}
            priority
          />
          <span className="brand__title">
            CareTech Digital Laboratory Document Scanner
          </span>
        </Link>

        <nav className="site-nav" aria-label="Main">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link key={item.href} href={item.href} className={active ? "active" : undefined}>
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
