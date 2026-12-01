import React, { useEffect, useRef, useState } from 'react';
import { X, Cloud, LogOut, CheckCircle2 } from 'lucide-react';
import * as api from '../api';
import { AuthUser } from '../types';

declare global {
  interface Window {
    google?: any;
  }
}

interface GoogleAuthModalProps {
  isOpen: boolean;
  onClose: () => void;
  user: AuthUser | null;
  lastSyncedAt: string | null;
  onAuthSuccess: (token: string, user: AuthUser, progress: any) => void;
  onSignOut: () => void;
  onManualSync: () => Promise<void>;
}

export const GoogleAuthModal: React.FC<GoogleAuthModalProps> = ({
  isOpen,
  onClose,
  user,
  lastSyncedAt,
  onAuthSuccess,
  onSignOut,
  onManualSync
}) => {
  const [oauthEnabled, setOauthEnabled] = useState(false);
  const [clientId, setClientId] = useState('');
  const [emailInput, setEmailInput] = useState('');
  const [nameInput, setNameInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const googleBtnRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!isOpen || user) return;
    api.fetchAuthConfig()
      .then(cfg => {
        setOauthEnabled(cfg.google_oauth_enabled);
        setClientId(cfg.google_client_id);
        if (cfg.google_oauth_enabled && cfg.google_client_id && window.google?.accounts?.id && googleBtnRef.current) {
          window.google.accounts.id.initialize({
            client_id: cfg.google_client_id,
            callback: async (response: any) => {
              if (!response?.credential) return;
              setLoading(true);
              setErrorMsg('');
              try {
                const res = await api.signInWithGoogle({ credential: response.credential });
                onAuthSuccess(res.token, res.user, res.progress);
                onClose();
              } catch (e: any) {
                setErrorMsg(e?.message || 'Google Sign-In failed');
              } finally {
                setLoading(false);
              }
            }
          });
          googleBtnRef.current.innerHTML = '';
          window.google.accounts.id.renderButton(googleBtnRef.current, {
            theme: 'outline',
            size: 'large',
            width: 320,
            text: 'signin_with',
            shape: 'rectangular'
          });
        }
      })
      .catch(() => {});
  }, [isOpen, user]);

  const handleProfileSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!emailInput.trim() || !emailInput.includes('@')) {
      setErrorMsg('Please enter your Google email address.');
      return;
    }
    setLoading(true);
    setErrorMsg('');
    try {
      const res = await api.signInWithGoogle({
        email: emailInput.trim(),
        name: nameInput.trim() || emailInput.split('@')[0]
      });
      onAuthSuccess(res.token, res.user, res.progress);
      onClose();
    } catch (err: any) {
      setErrorMsg(err?.message || 'Could not connect account');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-[#FAF6EE] rounded-2xl border border-[#D5CBB8] shadow-2xl max-w-md w-full overflow-hidden">
        <div className="px-6 py-4 bg-[#EFE6D5] border-b border-[#E2D9C8] flex items-center justify-between">
          <h3 className="font-handwriting text-2xl font-bold text-ink-black">
            {user ? 'Google Account & Progress Sync' : 'Sign in with Google'}
          </h3>
          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-black/10 text-ink-pencil transition cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-6 space-y-5 font-sans">
          {user ? (
            <div className="space-y-4">
              <div className="flex items-center gap-3.5 p-4 bg-white rounded-xl border border-[#E2D9C8]">
                {user.picture ? (
                  <img src={user.picture} alt={user.name} className="w-11 h-11 rounded-full border border-[#E2D9C8]" />
                ) : (
                  <div className="w-11 h-11 rounded-full bg-[#8B5A2B] text-white font-bold flex items-center justify-center text-base">
                    {(user.name || user.email)[0].toUpperCase()}
                  </div>
                )}
                <div className="min-w-0 flex-1">
                  <div className="text-sm font-bold text-ink-black truncate">{user.name}</div>
                  <div className="text-xs text-ink-pencil truncate">{user.email}</div>
                </div>
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
              </div>

              <div className="p-3.5 bg-white rounded-xl border border-[#E2D9C8] text-xs text-ink-pencil space-y-1">
                <div className="font-semibold text-ink-black">Progress Saved Automatically</div>
                <p>Studied topics, CBT exam scores, Leitner flashcards, mistakes notebook, and notes sync to your account.</p>
                {lastSyncedAt && (
                  <p className="text-[11px] text-emerald-700 font-medium pt-1">
                    Last synced: {new Date(lastSyncedAt).toLocaleString()}
                  </p>
                )}
              </div>

              <div className="flex items-center justify-between gap-2 pt-1">
                <button
                  onClick={onManualSync}
                  disabled={loading}
                  className="flex-1 px-4 py-2 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-lg transition flex items-center justify-center gap-1.5 cursor-pointer"
                >
                  <Cloud className="w-3.5 h-3.5" />
                  <span>Sync Progress Now</span>
                </button>
                <button
                  onClick={() => {
                    onSignOut();
                    onClose();
                  }}
                  className="px-4 py-2 bg-white hover:bg-rose-50 border border-[#CBD5E1] text-ink-red text-xs font-bold rounded-lg transition flex items-center gap-1.5 cursor-pointer"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span>Sign Out</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <p className="text-xs text-ink-pencil leading-relaxed">
                Sign in with your Google account to save your studied topics, exam history, resolved mistakes, flashcards, and personal notes across sessions.
              </p>

              {errorMsg && (
                <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 font-medium">
                  {errorMsg}
                </div>
              )}

              {oauthEnabled && clientId ? (
                <div className="flex flex-col items-center py-2 space-y-2">
                  <div ref={googleBtnRef} />
                </div>
              ) : (
                <form onSubmit={handleProfileSignIn} className="space-y-3">
                  <div className="space-y-1.5">
                    <label className="text-[11px] font-bold uppercase tracking-wider text-ink-pencil block">
                      Google Email Address
                    </label>
                    <input
                      type="email"
                      required
                      value={emailInput}
                      onChange={e => setEmailInput(e.target.value)}
                      placeholder="you@gmail.com"
                      className="w-full px-3 py-2 text-xs rounded-lg border border-[#CBD5E1] bg-white focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
                    />
                  </div>
                  <div className="space-y-1.5">
                    <label className="text-[11px] font-bold uppercase tracking-wider text-ink-pencil block">
                      Display Name
                    </label>
                    <input
                      type="text"
                      value={nameInput}
                      onChange={e => setNameInput(e.target.value)}
                      placeholder="e.g. Abdulmalik"
                      className="w-full px-3 py-2 text-xs rounded-lg border border-[#CBD5E1] bg-white focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full py-2.5 bg-white hover:bg-[#F4EEE0] border border-[#CBD5E1] text-ink-black text-xs font-bold rounded-lg shadow-xs transition flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <svg className="w-4 h-4" viewBox="0 0 24 24">
                      <path fill="#4285F4" d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17z"/>
                      <path fill="#34A853" d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24z"/>
                      <path fill="#FBBC05" d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14z"/>
                      <path fill="#EA4335" d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96z"/>
                    </svg>
                    <span>{loading ? 'Connecting...' : 'Sign in with Google Account'}</span>
                  </button>
                  <p className="text-[10px] text-ink-pencil leading-relaxed">
                    To activate full Google One-Tap OAuth popup in production, add <code className="px-1 bg-[#EFE6D5] rounded">GOOGLE_CLIENT_ID</code> to your Vercel Environment Variables.
                  </p>
                </form>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
