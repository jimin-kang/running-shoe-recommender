import "./PreferenceForm.css"
import { getRecommendationsApiRecommendationsPost } from "@/client/sdk.gen"
import React, { useState } from "react";
import type { FormEvent } from "react";
import type { NumericTraitPreference, CategoricalTraitPreferencePlate, CategoricalTraitPreferenceCushionLevel, CategoricalTraitPreferenceResponsiveness, CategoricalTraitPreferenceUseCase, Recommendation, PreferenceRequest } from "@/client/types.gen"
import { formatRideSpec } from "@/utils/format";
import { cushionLevels, plates, responsivenessLevels, useCases } from "@/types";
import { DEFAULT_IMPORTANCE } from "@/constants"

type PreferenceFormProps = {
    onDataLoaded: (recommendations: Recommendation[]) => void;
};


function validateNumericTrait(
    label: string,
    trait: NumericTraitPreference,
): string | null {
    const { value, greater_than, less_than } = trait;

    if (value === null) {
        return `${label}: desired value is required.`;
    }

    if (greater_than != null && less_than != null && greater_than > less_than) {
        return `${label}: minimum cannot be greater than maximum.`;
    }

    if (greater_than != null && value < greater_than) {
        return `${label}: desired value must be at least ${greater_than}.`;
    }

    if (less_than != null && value > less_than) {
        return `${label}: desired value must be at most ${less_than}.`;
    }

    return null;
}

export default function PreferenceForm({
    onDataLoaded,
}: PreferenceFormProps) {
    // Weight & stack default values are approximate averages taken from here -> https://runningshoedb.com/en/
    const [weight, setWeight] = useState<NumericTraitPreference>({
        value: 260,
        greater_than: null,
        less_than: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [forefootStack, setForefootStack] = useState<NumericTraitPreference>({
        value: 30,
        greater_than: null,
        less_than: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [heelStack, setHeelStack] = useState<NumericTraitPreference>({
        value: 35,
        greater_than: null,
        less_than: null,
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });


    const [plate, setPlate] = useState<CategoricalTraitPreferencePlate>({
        value: 'none',
        importance: DEFAULT_IMPORTANCE,
        constraint: false,
    });

    const [cushion, setCushion] =
        useState<CategoricalTraitPreferenceCushionLevel>({
            value: 'medium',
            importance: DEFAULT_IMPORTANCE,
            constraint: false,
        });

    const [responsiveness, setResponsiveness] =
        useState<CategoricalTraitPreferenceResponsiveness>({
            value: 'medium',
            importance: DEFAULT_IMPORTANCE,
            constraint: false,
        });

    const [useCase, setUseCase] = useState<CategoricalTraitPreferenceUseCase>({
        value: 'daily',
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

        const payload: PreferenceRequest = {
            weight_g: weight,
            forefoot_stack_mm: forefootStack,
            heel_stack_mm: heelStack,
            plate: plate,
            cushion: cushion,
            responsiveness: responsiveness,
            use_case: useCase,
        };

        try {
            const { data, error } = await getRecommendationsApiRecommendationsPost({
                body: payload
            })

            if (error) {
                const errorMsg = error.detail !== undefined
                    ? `Unable to fetch recommendations: ${error.detail}`
                    : "Unable to fetch recommendations: check the server logs."

                throw new Error(errorMsg);
            }

            console.log(data)
            onDataLoaded(data.recommendations);
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to fetch recommendations. Please try again.",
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
                    options={cushionLevels}
                    onChange={setCushion}
                />
                <CategoricalTraitFields
                    label="Plate"
                    trait={plate}
                    options={plates}
                    onChange={setPlate}
                />
                <CategoricalTraitFields
                    label="Responsiveness"
                    trait={responsiveness}
                    options={responsivenessLevels}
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
                    options={useCases}
                    onChange={setUseCase}
                />
            </TraitCard>

            <div className="relative inline-block">

                <button
                    type="submit"
                    disabled={isSubmitting}
                    className="w-full rounded-lg bg-indigo-600 px-4 py-3 font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                    {isSubmitting ? "Loading..." : "Get Recommendations"}
                </button>

                {error && (
                    <Alert
                    message={error}
                    onClose={() => setError(null)}
                    />
                )}
            </div>
        </form>
    );
}


interface AlertProps {
  message: string;
  onClose?: () => void;
}

export const Alert: React.FC<AlertProps> = ({ message, onClose }) => {
  const [isVisible, setIsVisible] = useState(true);

  if (!isVisible) return null;

  const handleClose = () => {
    setIsVisible(false);
    onClose?.();
  };

  return (
    <div
      role="alert"
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '12px 16px',
        backgroundColor: '#fee2e2',
        color: '#991b1b',
        borderRadius: '6px',
      }}
    >
      <span>{message}</span>
      <button
        type="button"
        onClick={handleClose}
        aria-label="Close alert"
        style={{
          background: 'transparent',
          border: 'none',
          cursor: 'pointer',
          fontWeight: 'bold',
          marginLeft: '12px',
        }}
      >
        ✕
      </button>
    </div>
  );
};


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
    trait: NumericTraitPreference;
    onChange: React.Dispatch<React.SetStateAction<NumericTraitPreference>>;
}) {
    function update<K extends keyof NumericTraitPreference>(
        key: K,
        value: NumericTraitPreference[K],
    ) {
        onChange((current) => ({ ...current, [key]: value }));
    }

    return (
        <div className="space-y-3 rounded-lg bg-gray-50 p-3">
            <h4 className="font-medium">{label}</h4>

            <Slider
                label="Desired"
                unit={unit}
                min={min}
                max={max}
                value={trait.value}
                onChange={(value) => update("value", value)}
            />
            <NullableSlider
                label="Minimum"
                unit={unit}
                min={min}
                max={max}
                value={trait.greater_than}
                onChange={(value) => update("greater_than", value)}
            />
            <NullableSlider
                label="Maximum"
                unit={unit}
                min={min}
                max={max}
                value={trait.less_than}
                onChange={(value) => update("less_than", value)}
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

function Slider({
    label,
    unit,
    min,
    max,
    value,
    onChange
}: {
    label: string;
    unit: string;
    min: number;
    max: number;
    value: number;
    onChange: (value: number) => void
}) {
    return (
        <div className="space-y-1">
            <div className="flex items-center justify-between gap-3">
                <label className="text-sm text-gray-700">
                    {label}:{" "}
                    {`${value} ${unit}`}
                </label>
            </div>

            <input
                type="range"
                min={min}
                max={max}
                step={1}
                value={value}
                onChange={(event) => onChange(Number(event.target.value))}
                className="w-full disabled:opacity-30"
                required={true}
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
    value: number | null | undefined;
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


type CategoricalTraitPreference =
    | CategoricalTraitPreferencePlate
    | CategoricalTraitPreferenceCushionLevel
    | CategoricalTraitPreferenceResponsiveness
    | CategoricalTraitPreferenceUseCase;

function CategoricalTraitFields<T extends CategoricalTraitPreference>({
    label,
    trait,
    options,
    onChange,
}: {
    label: string;
    trait: T;
    options: readonly T["value"][];
    onChange: React.Dispatch<React.SetStateAction<T>>;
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
                            value: event.target.value as T["value"],
                        }))
                    }
                    className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                >
                    {options.map((option) => (
                        <option key={option} value={option}>
                            {formatRideSpec(option)}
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
    constraint: boolean | undefined;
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
                    checked={constraint ?? false}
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