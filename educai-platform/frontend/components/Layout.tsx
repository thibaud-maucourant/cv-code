import React, { ReactNode } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { useRouter } from 'next/router';

interface LayoutProps {
  children: ReactNode;
  title?: string;
}

export default function Layout({ children, title = 'EducAI - Plateforme Éducative' }: LayoutProps) {
  const router = useRouter();

  // Navigation links
  const navLinks = [
    { name: 'Accueil', path: '/' },
    { name: 'Exercices', path: '/exercises' },
    { name: 'Leçons', path: '/lessons' },
    { name: 'Profil', path: '/profile' },
  ];

  // Check if a link is active
  const isActive = (path: string) => router.pathname === path;

  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="description" content="Plateforme éducative intelligente pour élèves, professeurs et adultes en reconversion" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="main-layout">
        {/* Navbar */}
        <nav className="navbar sticky top-0 z-50">
          <div className="navbar-container">
            <div className="flex items-center justify-between h-16">
              {/* Brand */}
              <Link href="/" className="navbar-brand">
                EducAI
              </Link>

              {/* Navigation Links */}
              <div className="hidden md:flex items-center space-x-8">
                {navLinks.map((link) => (
                  <Link
                    key={link.path}
                    href={link.path}
                    className={`navbar-link ${
                      isActive(link.path) ? 'navbar-link-active' : ''
                    }`}
                  >
                    {link.name}
                  </Link>
                ))}
              </div>

              {/* Mobile menu button */}
              <div className="md:hidden">
                <button
                  type="button"
                  className="text-text-secondary hover:text-primary-600 focus:outline-none"
                  onClick={() => {
                    // Mobile menu toggle logic would go here
                    console.log('Mobile menu clicked');
                  }}
                >
                  <svg
                    className="h-6 w-6"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M4 6h16M4 12h16M4 18h16"
                    />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="main-container">{children}</main>

        {/* Footer */}
        <footer className="bg-card-background border-t border-border-color mt-auto">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="flex flex-col md:flex-row justify-between items-center">
              <div className="mb-4 md:mb-0">
                <span className="text-text-secondary">
                  © {new Date().getFullYear()} EducAI. Tous droits réservés.
                </span>
              </div>
              <div className="flex space-x-6">
                <Link href="/about" className="text-text-secondary hover:text-primary-600">
                  À propos
                </Link>
                <Link href="/contact" className="text-text-secondary hover:text-primary-600">
                  Contact
                </Link>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </>
  );
}
