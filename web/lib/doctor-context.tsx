"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";

interface DoctorContextValue {
  doctorId: string | null;
  setDoctorId: (id: string | null) => void;
  logout: () => void;
  /** True once we've checked localStorage on the client - avoids a
   * redirect-to-/login flash before hydration settles. */
  isHydrated: boolean;
}

const DoctorContext = createContext<DoctorContextValue>({
  doctorId: null,
  setDoctorId: () => {},
  logout: () => {},
  isHydrated: false,
});

const STORAGE_KEY = "bellaverse_selected_doctor_id";

export function DoctorProvider({ children }: { children: ReactNode }) {
  const [doctorId, setDoctorIdState] = useState<string | null>(null);
  const [isHydrated, setIsHydrated] = useState(false);

  useEffect(() => {
    const stored = typeof window !== "undefined" ? window.localStorage.getItem(STORAGE_KEY) : null;
    if (stored) setDoctorIdState(stored);
    setIsHydrated(true);
  }, []);

  const setDoctorId = (id: string | null) => {
    setDoctorIdState(id);
    if (typeof window !== "undefined") {
      if (id) window.localStorage.setItem(STORAGE_KEY, id);
      else window.localStorage.removeItem(STORAGE_KEY);
    }
  };

  const logout = () => setDoctorId(null);

  return (
    <DoctorContext.Provider value={{ doctorId, setDoctorId, logout, isHydrated }}>
      {children}
    </DoctorContext.Provider>
  );
}

export function useDoctor() {
  return useContext(DoctorContext);
}
