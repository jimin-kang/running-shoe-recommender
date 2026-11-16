import type { CushionLevel, Plate, Responsiveness, UseCase } from "@/client/types.gen";

// Type definitions that extract the values from the generated type aliases to populate shoe preference drop down menus.
// NOTE: if any options are added to these traits, these will have to be manually updated.

export const cushionLevels = [
  'low',
  'medium',
  'high',
] as const satisfies readonly CushionLevel[];

export const responsivenessLevels = [
  'low',
  'medium',
  'high',
] as const satisfies readonly Responsiveness[];

export const plates = [
  'carbon',
  'nylon',
  'none',
] as const satisfies readonly Plate[];

export const useCases = [
  'daily',
  'tempo',
  'long',
  'race',
] as const satisfies readonly UseCase[];

// export type Shoe = {
//     id: number
//     brand: string
//     model: string

//     weight_g?: number
//     heel_stack_mm?: number
//     forefoot_stack_mm?: number
//     drop_mm?: number

//     terrain?: string

//     use_case?: UseCaseType
//     plate?: PlateType
//     cushion?: CushionLevelType
//     responsiveness?: ResponsivenessType
// }



// export type PlateType = typeof Plate[keyof typeof Plate];
// export const Plate = {
//     NONE: "none",
//     NYLON: "nylon",
//     CARBON: "carbon",
// } as const;

// export type CushionLevelType = typeof CushionLevel[keyof typeof CushionLevel];
// export const CushionLevel = {
//     LOW: "low",
//     MEDIUM: "medium",
//     HIGH: "high",
// } as const;

// export type ResponsivenessType = typeof Responsiveness[keyof typeof Responsiveness];
// export const Responsiveness = {
//     LOW: "low",
//     MEDIUM: "medium",
//     HIGH: "high",
// } as const;

// export type UseCaseType = typeof UseCase[keyof typeof UseCase];
// export const UseCase = {
//     DAILY: "daily",
//     TEMPO: "tempo",
//     LONG: "long",
//     RACE: "race",
// } as const


// export type ShoeRecommendation = {
//     shoe: Shoe;
//     score: number;
//     pros: string[];
//     cons: string[];
// };

// export type RecommendationCardProps = {
//     recommendation: ShoeRecommendation;
// };