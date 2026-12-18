import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import * as api from "../api/client";

interface AuthValue {
  email: string | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string) => Promise<void>;
  signOut: () => void;
}

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [email, setEmail] = useState<string | null>(null);
  const [loading, setLoading] = useState(Boolean(api.getToken()));

  const signOut = useCallback(() => {
    api.setToken(null);
    setEmail(null);
  }, []);

  useEffect(() => {
    api.onUnauthorized(signOut);
    if (!api.getToken()) return;
    api.me().then((u) => setEmail(u.email)).catch(signOut).finally(() => setLoading(false));
  }, [signOut]);

  const signIn = useCallback(async (mail: string, password: string) => {
    api.setToken(await api.login(mail, password));
    setEmail((await api.me()).email);
  }, []);

  const signUp = useCallback(
    async (mail: string, password: string) => {
      await api.register(mail, password);
      await signIn(mail, password);
    },
    [signIn],
  );

  const value = useMemo(() => ({ email, loading, signIn, signUp, signOut }), [email, loading, signIn, signUp, signOut]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
