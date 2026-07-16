"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useDoctor } from "@/lib/doctor-context";
import type { Doctor } from "@/lib/types";

export default function DoctorSelector() {
  const { doctorId, setDoctorId } = useDoctor();
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [error, setError] = useState(false);

  useEffect(() => {
    api
      .listDoctors()
      .then((list) => {
        setDoctors(list);
        if (!doctorId && list.length > 0) setDoctorId(list[0].id);
      })
      .catch(() => setError(true));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (error) {
    return <span className="text-xs text-red-500">Backend unreachable</span>;
  }

  return (
    <select
      className="text-sm border border-slate-300 rounded-lg px-2 py-1.5 bg-white"
      value={doctorId || ""}
      onChange={(e) => setDoctorId(e.target.value || null)}
    >
      <option value="" disabled>
        {doctors.length ? "Select doctor" : "No doctors seeded yet"}
      </option>
      {doctors.map((d) => (
        <option key={d.id} value={d.id}>
          {d.name}
        </option>
      ))}
    </select>
  );
}
