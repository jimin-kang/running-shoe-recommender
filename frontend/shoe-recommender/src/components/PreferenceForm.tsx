import "./PreferenceForm.css"
import React, { useState } from "react";
import type { FormEvent } from "react";
import { RECOMMENDATION_API } from "@/constants";
import { CushionLevel, Plate, Responsiveness, UseCase } from "@/types";
import type { ShoeRecommendation } from "@/types";

type PreferenceFormProps = {
    onDataLoaded: (recommendations: ShoeRecommendation[]) => void;
};

type NumericTrait = {
    value: number | null;
    min: number | null;
    max: number | null;
    importance: number;
    constraint: boolean;
};

type CategoricalTrait<T extends string> = {
    value: T;
    importance: number;
    constraint: boolean;
};

const DEFAULT_IMPORTANCE = 0.5;

type NumericTraitName = "Weight" | "Forefoot Stack" | "Heel Stack";

function validateNumericTrait(
    label: NumericTraitName,
    trait: NumericTrait,
): string | null {
    const { value, min, max } = trait;

    if (value === null) {
        return `${label}: desired value is required.`;
    }

    if (min !== null && max !== null && min > max) {
        return `${label}: minimum cannot be greater than maximum.`;
    }

    if (min !== null && value < min) {
        return `${label}: desired value must be at least ${min}.`;
    }

    if (max !== null && value > max) {
        return `${label}: desired value must be at most ${max}.`;
    }

    return null;
}

export default function PreferenceForm({
    onDataLoaded,
}: PreferenceFormProps) {
    const [weight, setWeight] = useState<NumericTrait>({
        value: null,
        min: null,
        max: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [forefootStack, setForefootStack] = useState<NumericTrait>({
        value: null,
        min: null,
        max: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [heelStack, setHeelStack] = useState<NumericTrait>({
        value: null,
        min: null,
        max: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [plate, setPlate] = useState<CategoricalTrait<PlateType>>({
        value: Plate.NONE,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [cushion, setCushion] =
        useState<CategoricalTrait<CushionLevelType>>({
            value: CushionLevel.MEDIUM,
            importance: DEFAULT_IMPORTANCE,
            constraint: false,
        });

    const [responsiveness, setResponsiveness] =
        useState<CategoricalTrait<ResponsivenessType>>({
            value: Responsiveness.MEDIUM,
            importance: DEFAULT_IMPORTANCE,
            constraint: false,
        });

    const [useCase, setUseCase] = useState<CategoricalTrait<UseCaseType>>({
        value: UseCase.DAILY,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [error, setError] = useState<string | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        // Validate desired values for all numeric attributes are supplied
        const validationErrors = [
            validateNumericTrait("Weight", weight),
            validateNumericTrait("Forefoot Stack", forefootStack),
            validateNumericTrait("Heel Stack", heelStack),
        ].filter((message): message is string => message !== null);

        if (validationErrors.length > 0) {
            setError(validationErrors.join(" "));
            return;
        }

        event.preventDefault();
        setError(null);
        setIsSubmitting(true);

        const payload = {
            weight_g: {
                value: weight.value,
                importance: weight.importance,
                constraint: weight.constraint,
                less_than: weight.max,
                greater_than: weight.min,
                equal_to: weight.value,
            },
            forefoot_stack_mm: {
                value: forefootStack.value,
                importance: forefootStack.importance,
                constraint: forefootStack.constraint,
                less_than: forefootStack.max,
                greater_than: forefootStack.min,
                equal_to: forefootStack.value,
            },
            heel_stack_mm: {
                value: heelStack.value,
                importance: heelStack.importance,
                constraint: heelStack.constraint,
                less_than: heelStack.max,
                greater_than: heelStack.min,
                equal_to: heelStack.value,
            },
            plate: plate,
            cushion: cushion,
            responsiveness: responsiveness,
            use_case: useCase,
        };

        try {
            const response = await fetch(RECOMMENDATION_API, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                throw new Error(`Request failed (${response.status})`);
            }

            const data = await response.json();
            onDataLoaded(data.recommendations);
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to load recommendations. Please try again.",
            );
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <form onSubmit={handleSubmit} className="space-y-6">
            <TraitCard
                title="Physical Traits"
                description="Set preferred shoe weight and stack heights."
            >
                <NumericTraitFields
                    label="Weight"
                    unit="g"
                    min={100}
                    max={400}
                    trait={weight}
                    onChange={setWeight}
                />
                <NumericTraitFields
                    label="Forefoot Stack"
                    unit="mm"
                    min={0}
                    max={50}
                    trait={forefootStack}
                    onChange={setForefootStack}
                />
                <NumericTraitFields
                    label="Heel Stack"
                    unit="mm"
                    min={0}
                    max={50}
                    trait={heelStack}
                    onChange={setHeelStack}
                />
            </TraitCard>

            <TraitCard
                title="Ride Characteristics"
                description="Choose the ride feel and features you prefer."
            >
                <CategoricalTraitFields
                    label="Cushioning"
                    trait={cushion}
                    options={Object.values(CushionLevel)}
                    onChange={setCushion}
                />
                <CategoricalTraitFields
                    label="Plate"
                    trait={plate}
                    options={Object.values(Plate)}
                    onChange={setPlate}
                />
                <CategoricalTraitFields
                    label="Responsiveness"
                    trait={responsiveness}
                    options={Object.values(Responsiveness)}
                    onChange={setResponsiveness}
                />
            </TraitCard>

            <TraitCard
                title="Usage"
                description="Choose what you mainly want the shoe for."
            >
                <CategoricalTraitFields
                    label="Use Case"
                    trait={useCase}
                    options={Object.values(UseCase)}
                    onChange={setUseCase}
                />
            </TraitCard>

            {error && (
                <p role="alert" className="text-sm text-red-600">
                    {error}
                </p>
            )}

            <button
                type="submit"
                disabled={isSubmitting}
                className="w-full rounded-lg bg-indigo-600 px-4 py-3 font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
                {isSubmitting ? "Loading..." : "Get Recommendations"}
            </button>
        </form>
    );
}

type PlateType = (typeof Plate)[keyof typeof Plate];
type CushionLevelType = (typeof CushionLevel)[keyof typeof CushionLevel];
type ResponsivenessType =
    (typeof Responsiveness)[keyof typeof Responsiveness];
type UseCaseType = (typeof UseCase)[keyof typeof UseCase];

function TraitCard({
    title,
    description,
    children,
}: {
    title: string;
    description: string;
    children: React.ReactNode;
}) {
    return (
        <section className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
            <div className="mb-4">
                <h3 className="text-lg font-semibold preference-form-header">{title}</h3>
                <p className="mt-1 text-sm text-gray-500">{description}</p>
            </div>
            <div className="space-y-5">{children}</div>
        </section>
    );
}

function NumericTraitFields({
    label,
    unit,
    min,
    max,
    trait,
    onChange,
}: {
    label: string;
    unit: string;
    min: number;
    max: number;
    trait: NumericTrait;
    onChange: React.Dispatch<React.SetStateAction<NumericTrait>>;
}) {
    function update<K extends keyof NumericTrait>(
        key: K,
        value: NumericTrait[K],
    ) {
        onChange((current) => ({ ...current, [key]: value }));
    }

    return (
        <div className="space-y-3 rounded-lg bg-gray-50 p-3">
            <h4 className="font-medium">{label}</h4>

            <NullableSlider
                label="Desired"
                unit={unit}
                min={min}
                max={max}
                value={trait.value}
                onChange={(value) => update("value", value)}
                required={true}
            />
            <NullableSlider
                label="Minimum"
                unit={unit}
                min={min}
                max={max}
                value={trait.min}
                onChange={(value) => update("min", value)}
            />
            <NullableSlider
                label="Maximum"
                unit={unit}
                min={min}
                max={max}
                value={trait.max}
                onChange={(value) => update("max", value)}
            />

            <TraitOptions
                constraint={trait.constraint}
                importance={trait.importance}
                onConstraintChange={(value) => update("constraint", value)}
                onImportanceChange={(value) => update("importance", value)}
            />
        </div>
    );
}

function NullableSlider({
    label,
    unit,
    min,
    max,
    value,
    onChange,
    required = false,
}: {
    label: string;
    unit: string;
    min: number;
    max: number;
    value: number | null;
    onChange: (value: number | null) => void;
    required?: boolean
}) {
    const enabled = value !== null;

    return (
        <div className="space-y-1">
            <div className="flex items-center justify-between gap-3">
                <label className="text-sm text-gray-700">
                    {label}
                    {required && <span className="ml-1 text-red-600">*</span>}:{" "}
                    {enabled ? `${value} ${unit}` : "Not set"}
                </label>
                <label className="flex items-center gap-1 text-xs text-gray-500">
                    <input
                        type="checkbox"
                        checked={enabled}
                        onChange={(event) =>
                            onChange(event.target.checked ? Math.round((min + max) / 2) : null)
                        }
                    />
                    Set
                </label>
            </div>

            <input
                type="range"
                min={min}
                max={max}
                step={1}
                value={value ?? min}
                disabled={!enabled}
                onChange={(event) => onChange(Number(event.target.value))}
                className="w-full disabled:opacity-30"
                required={required}
            />
        </div>
    );
}

function CategoricalTraitFields<T extends string>({
    label,
    trait,
    options,
    onChange,
}: {
    label: string;
    trait: CategoricalTrait<T>;
    options: readonly T[];
    onChange: React.Dispatch<React.SetStateAction<CategoricalTrait<T>>>;
}) {
    return (
        <div className="space-y-3 rounded-lg bg-gray-50 p-3">
            <label className="block space-y-1">
                <span className="text-sm font-medium">{label}</span>
                <select
                    value={trait.value}
                    onChange={(event) =>
                        onChange((current) => ({
                            ...current,
                            value: event.target.value as T,
                        }))
                    }
                    className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                >
                    {options.map((option) => (
                        <option key={option} value={option}>
                            {option}
                        </option>
                    ))}
                </select>
            </label>

            <TraitOptions
                constraint={trait.constraint}
                importance={trait.importance}
                onConstraintChange={(value) =>
                    onChange((current) => ({ ...current, constraint: value }))
                }
                onImportanceChange={(value) =>
                    onChange((current) => ({ ...current, importance: value }))
                }
            />
        </div>
    );
}

function TraitOptions({
    constraint,
    importance,
    onConstraintChange,
    onImportanceChange,
}: {
    constraint: boolean;
    importance: number;
    onConstraintChange: (value: boolean) => void;
    onImportanceChange: (value: number) => void;
}) {
    return (
        <div className="space-y-3 border-t border-gray-200 pt-3">
            <label className="flex items-center justify-between text-sm">
                <span>Dealbreaker</span>
                <input
                    type="checkbox"
                    checked={constraint}
                    onChange={(event) => onConstraintChange(event.target.checked)}
                />
            </label>

            <div className="space-y-1">
                <label className="flex justify-between text-sm">
                    <span>Importance</span>
                    <span>{importance.toFixed(2)}</span>
                </label>
                <input
                    type="range"
                    min={0}
                    max={1}
                    step={0.01}
                    value={importance}
                    onChange={(event) => onImportanceChange(Number(event.target.value))}
                    className="w-full"
                />
            </div>
        </div>
    );
}