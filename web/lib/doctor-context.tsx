"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";

interface DoctorContextValue {
  doctorId: string | null;
  setDoctorId: (id: string | null) => void;
}

const DoctorContext = createContext<DoctorContextValue>({
  doctorId: null,
  setDoctorId: () => {},
});

const STORAGE_KEY = "bellaverse_selected_doctor_id";

export function DoctorProvider({ children }: { children: ReactNode }) {
  const [doctorId, setDoctorIdState] = useState<string | null>(null);

  useEffect(() => {
    const stored = typeof window !== "undefined" ? window.localStorage.getItem(STORAGE_KEY) : null;
    if (stored) setDoctorIdState(stored);
  }, []);

  const setDoctorId = (id: string | null) => {
    setDoctorIdState(id);
    if (typeof window !== "undefined") {
      if (id) window.localStorage.setItem(STORAGE_KEY, id);
      else window.localStorage.removeItem(STORAGE_KEY);
    }
  };

  return (
    <DoctorContext.Provider value={{ doctorId, setDoctorId }}>
      {children}
    </DoctorContext.Provider>
  );
}

export function useDoctor() {
  return useContext(DoctorContext);
}
