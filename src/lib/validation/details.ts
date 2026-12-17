/* Basic Details validation. Ranges are placeholders (ui-progress.md): weight 20-400 kg, height 80-260 cm,
   birth date 1900 to today, name 2-40 characters. */
export interface DetailsInput {
  realName: string;
  dateOfBirth: string;
  gender: string;
  weight: string;
  height: string;
}

export interface DetailsErrors {
  realName: string;
  dateOfBirth: string;
  weight: string;
  height: string;
}

export const GENDERS = ["Male", "Female", "Transgender"] as const;

const NAME_RE = /^[\p{L}][\p{L} .'-]{1,39}$/u;

export function validateDetails(d: DetailsInput, today: Date = new Date()): { errors: DetailsErrors; valid: boolean } {
  const errors: DetailsErrors = { realName: "", dateOfBirth: "", weight: "", height: "" };
  if (d.realName && !NAME_RE.test(d.realName.trim())) errors.realName = "INVALID NAME";
  if (d.dateOfBirth) {
    const dt = new Date(d.dateOfBirth);
    if (isNaN(dt.getTime()) || dt > today || dt.getFullYear() < 1900) errors.dateOfBirth = "INVALID DATE";
  }
  const w = parseFloat(d.weight);
  const h = parseFloat(d.height);
  if (d.weight !== "" && !(w >= 20 && w <= 400)) errors.weight = "INVALID WEIGHT";
  if (d.height !== "" && !(h >= 80 && h <= 260)) errors.height = "INVALID HEIGHT";
  const complete = !!(d.realName.trim() && d.dateOfBirth && d.gender && d.weight !== "" && d.height !== "");
  const valid = complete && !errors.realName && !errors.dateOfBirth && !errors.weight && !errors.height;
  return { errors, valid };
}
