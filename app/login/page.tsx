'use client';
import Link from 'next/link';
import { FormEvent, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api, setAccessToken } from '@/lib/api';
import { ArrowRight, FileText, Image as ImageIcon, Sparkles, ShieldCheck, WandSparkles } from 'lucide-react';

type LoginResponse = { access_token: string; token_type: string };

export default function LoginPage() {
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
      const result = await api<LoginResponse>('/api/v1/auth/login', {
        method: 'POST',
        json: { email, password },
      });
      setAccessToken(result.access_token);
      router.replace('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to sign in. Check that the API is running.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-visual">
        <Link href="/login" className="auth-brand">
          <span className="auth-brand-icon auth-logo-mark"><img src="/logo.jpeg" alt="Chin Tap Dam Dam AI" /></span>
          <span>Chin Tap Dam Dam <b>AI</b></span>
        </Link>
        <div className="auth-visual-copy">
          <span className="auth-kicker"><WandSparkles size={14} /> YOUR IDEAS, AMPLIFIED</span>
          <h1>One workspace.<br /><span>Infinite possibilities.</span></h1>
          <p>Think, learn and create with your personal AI assistant. Turn questions into clarity and ideas into something real.</p>
          <div className="auth-feature-list">
            <div><span><Sparkles size={17} /></span><div><strong>AI conversations</strong><small>Get helpful answers and explore ideas.</small></div></div>
            <div><span><FileText size={17} /></span><div><strong>Understand your PDFs</strong><small>Ask questions and make useful notes.</small></div></div>
            <div><span><ImageIcon size={17} /></span><div><strong>Create with AI</strong><small>Bring your imagination to life.</small></div></div>
          </div>
        </div>
        <div className="auth-visual-footer"><ShieldCheck size={15} /> Your workspace. Your work. Securely yours.</div>
        <div className="auth-orb auth-orb-one" /><div className="auth-orb auth-orb-two" />
      </section>

      <section className="auth-form-side">
        <form className="auth-form-card" onSubmit={submit}>
          <div className="auth-mobile-brand"><span className="auth-brand-icon auth-logo-mark"><img src="/logo.jpeg" alt="Chin Tap Dam Dam AI" /></span> Chin Tap Dam Dam <b>AI</b></div>
          <p className="eyebrow">WELCOME BACK</p>
          <h2>Sign in to your workspace</h2>
          <p className="auth-description">Pick up where your creativity left off.</p>

          <label>Email address
            <input type="email" autoComplete="email" required value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" />
          </label>
          <label>Password
            <input type="password" autoComplete="current-password" required value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter your password" />
          </label>
          {error && <p className="error auth-error">{error}</p>}
          <button className="auth-submit" disabled={busy}>{busy ? 'Signing in…' : <>Sign in <ArrowRight size={17} /></>}</button>
          <p className="auth-switch">New to Chin Tap Dam Dam AI? <Link href="/register">Create an account</Link></p>
          <div className="auth-secure-note"><ShieldCheck size={14} /> Secure sign-in · Private workspace</div>
        </form>
      </section>
    </main>
  );
}
