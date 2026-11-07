export type Shoe = {
    id: number
    brand: string
    model: string

    weight_g?: number
    heel_stack_mm?: number
    forefoot_stack_mm?: number
    drop_mm?: number

    terrain?: string

    use_case?: typeof UseCase
    plate?: typeof Plate
    cushion?: typeof CushionLevel
    responsiveness?: typeof Responsiveness
}

export const Plate = {
    NONE: "none",
    NYLON: "nylon",
    CARBON: "carbon",
} as const;

export const CushionLevel = {
    LOW: "low",
    MEDIUM: "medium",
    HIGH: "high",
} as const;

export const Responsiveness = {
    LOW: "low",
    MEDIUM: "medium",
    HIGH: "high",
} as const;

export const UseCase = {
    DAILY: "daily",
    TEMPO: "tempo",
    LONG: "long",
    RACE: "race",
} as const


export type ShoeRecommendation = {
    shoe: Shoe;
    score: number;
    pros: string[];
    cons: string[];
};

export type RecommendationCardProps = {
    recommendation: ShoeRecommendation;
};