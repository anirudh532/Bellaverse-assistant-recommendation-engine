"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useDoctor } from "@/lib/doctor-context";
import type { Doctor, Specialty } from "@/lib/types";

const INTEREST_OPTIONS = [
  "botulinum_toxin", "dermal_fillers", "laser_treatments", "thread_lifts",
  "skincare", "body_contouring", "patient_safety", "practice_management",
  "regenerative_medicine", "hair_restoration",
];
const CONTENT_PREF_OPTIONS = ["forum_post", "article", "clinical_case"];

export default function ProfilePage() {
  const { doctorId } = useDoctor();
  const [doctor, setDoctor] = useState<Doctor | null>(null);
  const [specialties, setSpecialties] = useState<Specialty[]>([]);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (!doctorId) return;
    api.getDoctor(doctorId).then(setDoctor).catch(() => {});
    api.listSpecialties().then(setSpecialties).catch(() => {});
  }, [doctorId]);

  const toggle = (list: string[], value: string) =>
    list.includes(value) ? list.filter((v) => v !== value) : [...list, value];

  const handleSave = async () => {
    if (!doctor) return;
    setSaving(true);
    setSaved(false);
    try {
      const updated = await api.updateProfile(doctor.id, {
        interests: doctor.interests,
        content_preferences: doctor.content_preferences,
        practice_type: doctor.practice_type,
        specialty_id: doctor.specialty_id ?? undefined,
      });
      setDoctor(updated);
      setSaved(true);
    } finally {
      setSaving(false);
    }
  };

  if (!doctorId) return <p className="text-sm text-slate-500">Select a doctor from the top nav.</p>;
  if (!doctor) return <p className="text-sm text-slate-500">Loading profile...</p>;

  return (
    <div className="space-y-5 max-w-2xl">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">{doctor.name}</h1>
        <p className="text-sm text-slate-500">
          {doctor.email} - {doctor.years_experience} yrs experience - Reg #{doctor.registration_no}
        </p>
      </div>

      <div className="card space-y-4">
        <div>
          <label className="text-sm font-medium text-slate-700">Specialty</label>
          <select
            className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
            value={doctor.specialty_id ?? ""}
            onChange={(e) => setDoctor({ ...doctor, specialty_id: e.target.value })}
          >
            {specialties.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-700">Practice Type</label>
          <select
            className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
            value={doctor.practice_type}
            onChange={(e) => setDoctor({ ...doctor, practice_type: e.target.value })}
          >
            <option value="solo_clinic">Solo Clinic</option>
            <option value="group_practice">Group Practice</option>
            <option value="hospital">Hospital</option>
          </select>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-700">Topic Interests</label>
          <p className="text-xs text-slate-400 mb-2">Drives the "declared match" factor in your recommendations.</p>
          <div className="flex flex-wrap gap-2">
            {INTEREST_OPTIONS.map((opt) => (
              <button
                key={opt}
                type="button"
                onClick={() => setDoctor({ ...doctor, interests: toggle(doctor.interests, opt) })}
                className={`badge cursor-pointer ${
                  doctor.interests.includes(opt) ? "bg-brand-500 text-white" : "bg-slate-100 text-slate-600"
                }`}
              >
                {opt.replace(/_/g, " ")}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-700">Content Preferences</label>
          <div className="flex flex-wrap gap-2 mt-2">
            {CONTENT_PREF_OPTIONS.map((opt) => (
              <button
                key={opt}
                type="button"
                onClick={() => setDoctor({ ...doctor, content_preferences: toggle(doctor.content_preferences, opt) })}
                className={`badge cursor-pointer ${
                  doctor.content_preferences.includes(opt) ? "bg-brand-500 text-white" : "bg-slate-100 text-slate-600"
                }`}
              >
                {opt.replace(/_/g, " ")}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button className="btn-primary" onClick={handleSave} disabled={saving}>
            {saving ? "Saving..." : "Save Preferences"}
          </button>
          {saved && <span className="text-xs text-green-600">Saved</span>}
        </div>
      </div>
    </div>
  );
}
