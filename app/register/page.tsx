'use client';
import Link from 'next/link';
import { FormEvent, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { ArrowRight, FileText, Image as ImageIcon, Sparkles, ShieldCheck, WandSparkles } from 'lucide-react';

export default function RegisterPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const router = useRouter();

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      await api('/api/v1/auth/register', { method: 'POST', json: { email, password } });
      router.replace('/login?registered=1');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to create account. Check that the API is running.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-visual">
        <Link href="/register" className="auth-brand">
          <span className="auth-brand-icon auth-logo-mark"><img src="/logo.jpeg" alt="Chin Tap Dam Dam AI" /></span>
          <span>Chin Tap Dam Dam <b>AI</b></span>
        </Link>
        <div className="auth-visual-copy">
          <span className="auth-kicker"><WandSparkles size={14} /> START CREATING</span>
          <h1>Your next big idea<br /><span>starts right here.</span></h1>
          <p>One simple workspace for asking questions, learning from documents, making notes and creating images.</p>
          <div className="auth-feature-list">
            <div><span><Sparkles size={17} /></span><div><strong>Ask anything</strong><small>Explore ideas with your AI assistant.</small></div></div>
            <div><span><FileText size={17} /></span><div><strong>Learn faster</strong><small>Turn documents into clear notes.</small></div></div>
            <div><span><ImageIcon size={17} /></span><div><strong>Make it visual</strong><small>Generate images from your prompts.</small></div></div>
          </div>
        </div>
        <div className="auth-visual-footer"><ShieldCheck size={15} /> A focused space for your ideas.</div>
        <div className="auth-orb auth-orb-one" /><div className="auth-orb auth-orb-two" />
      </section>

      <section className="auth-form-side">
        <form className="auth-form-card" onSubmit={submit}>
          <div className="auth-mobile-brand"><span className="auth-brand-icon auth-logo-mark"><img src="/logo.jpeg" alt="Chin Tap Dam Dam AI" /></span> Chin Tap Dam Dam <b>AI</b></div>
          <p className="eyebrow">GET STARTED</p>
          <h2>Create your account</h2>
          <p className="auth-description">Your personal AI workspace is just a step away.</p>
          <label>Email address
            <input type="email" autoComplete="email" required value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" />
          </label>
          <label>Password
            <input type="password" autoComplete="new-password" minLength={8} required value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 8 characters" />
          </label>
          {error && <p className="error auth-error">{error}</p>}
          <button className="auth-submit" disabled={busy}>{busy ? 'Creating account…' : <>Create account <ArrowRight size={17} /></>}</button>
          <p className="auth-switch">Already have an account? <Link href="/login">Sign in</Link></p>
          <div className="auth-secure-note"><ShieldCheck size={14} /> Secure account · Private workspace</div>
        </form>
      </section>
    </main>
  );
}
