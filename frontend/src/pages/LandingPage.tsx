import { useNavigate } from 'react-router-dom';
import styles from './LandingPage.module.css';

export default function LandingPage() {
  const navigate = useNavigate();

  const handleGetStarted = () => {
    navigate('/login');
  };

  return (
    <div className={styles.landingPage}>
      {/* Navbar */}
      <nav className={styles.navbar}>
        <div className={styles.navbarContent}>
          <div className={styles.logo}>
            <span className={styles.logoIcon}>⚡</span>
            <span className={styles.logoText}>Omni Copilot</span>
          </div>
          <button className={styles.ctaButton} onClick={handleGetStarted}>
            Get Started
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className={styles.hero}>
        <div className={styles.heroContent}>
          <h1 className={styles.heroHeadline}>
            Your AI Assistant for Everything
          </h1>
          <p className={styles.heroSubheadline}>
            Search across Gmail, Drive, Calendar, Notion, and Slack from one unified interface. 
            Get instant answers with AI-powered insights.
          </p>
          <button className={styles.heroCta} onClick={handleGetStarted}>
            Get Started Free
          </button>
        </div>
      </section>

      {/* Integrations Strip */}
      <section className={styles.integrationsStrip}>
        <p className={styles.integrationsLabel}>Works with your favorite tools</p>
        <div className={styles.integrationsList}>
          <div className={styles.integrationIcon}>📧 Gmail</div>
          <div className={styles.integrationIcon}>📁 Drive</div>
          <div className={styles.integrationIcon}>📅 Calendar</div>
          <div className={styles.integrationIcon}>📝 Notion</div>
          <div className={styles.integrationIcon}>💬 Slack</div>
        </div>
      </section>

      {/* App Preview Mockup */}
      <section className={styles.appPreview}>
        <div className={styles.mockup}>
          <div className={styles.mockupHeader}>
            <div className={styles.mockupDots}>
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
          <div className={styles.mockupContent}>
            <div className={styles.mockupSidebar}></div>
            <div className={styles.mockupMain}>
              <div className={styles.mockupMessage}></div>
              <div className={styles.mockupMessage}></div>
              <div className={styles.mockupCards}>
                <div className={styles.mockupCard}></div>
                <div className={styles.mockupCard}></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className={styles.features}>
        <h2 className={styles.featuresTitle}>Everything you need, in one place</h2>
        <div className={styles.featuresGrid}>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>🔍</div>
            <h3 className={styles.featureTitle}>Universal Search</h3>
            <p className={styles.featureDescription}>
              Search across all your tools simultaneously. No more switching between apps.
            </p>
          </div>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>✨</div>
            <h3 className={styles.featureTitle}>Smart Summaries</h3>
            <p className={styles.featureDescription}>
              Get AI-powered summaries that combine information from multiple sources.
            </p>
          </div>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>✅</div>
            <h3 className={styles.featureTitle}>Task Extraction</h3>
            <p className={styles.featureDescription}>
              Automatically identify action items from emails, meetings, and messages.
            </p>
          </div>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>🔗</div>
            <h3 className={styles.featureTitle}>Context Linking</h3>
            <p className={styles.featureDescription}>
              See connections between documents, emails, and conversations automatically.
            </p>
          </div>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>🔒</div>
            <h3 className={styles.featureTitle}>Privacy First</h3>
            <p className={styles.featureDescription}>
              Your data stays secure. We only access what you explicitly authorize.
            </p>
          </div>
          <div className={styles.featureCard}>
            <div className={styles.featureIcon}>🚀</div>
            <h3 className={styles.featureTitle}>8+ Integrations</h3>
            <p className={styles.featureDescription}>
              Connect Gmail, Drive, Calendar, Notion, Slack, and more coming soon.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className={styles.howItWorks}>
        <h2 className={styles.howItWorksTitle}>How it works</h2>
        <div className={styles.steps}>
          <div className={styles.step}>
            <div className={styles.stepNumber}>1</div>
            <h3 className={styles.stepTitle}>Connect Your Tools</h3>
            <p className={styles.stepDescription}>
              Securely link your Gmail, Drive, Calendar, Notion, and Slack accounts in minutes.
            </p>
          </div>
          <div className={styles.step}>
            <div className={styles.stepNumber}>2</div>
            <h3 className={styles.stepTitle}>Ask Anything</h3>
            <p className={styles.stepDescription}>
              Type natural language questions and let our AI search across all your connected tools.
            </p>
          </div>
          <div className={styles.step}>
            <div className={styles.stepNumber}>3</div>
            <h3 className={styles.stepTitle}>Get Instant Answers</h3>
            <p className={styles.stepDescription}>
              Receive synthesized responses with source attribution and relevant context.
            </p>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className={styles.finalCta}>
        <h2 className={styles.finalCtaTitle}>Ready to supercharge your productivity?</h2>
        <p className={styles.finalCtaSubtitle}>
          Join thousands of users who are already working smarter with Omni Copilot.
        </p>
        <button className={styles.finalCtaButton} onClick={handleGetStarted}>
          Get Started Free
        </button>
      </section>

      {/* Footer */}
      <footer className={styles.footer}>
        <div className={styles.footerContent}>
          <div className={styles.footerLogo}>
            <span className={styles.logoIcon}>⚡</span>
            <span className={styles.logoText}>Omni Copilot</span>
          </div>
          <p className={styles.footerText}>
            © 2026 Omni Copilot. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
