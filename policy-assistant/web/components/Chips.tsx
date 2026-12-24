type Props = {
  label: string;
  options: string[];
  chosen: string[];
  onPick: (name: string) => void;
  /** 여러 개를 고를 수 있는 목록이면 ✓와 +를 붙인다 */
  multiple?: boolean;
};

export default function Chips({ label, options, chosen, onPick, multiple }: Props) {
  return (
    <>
      <p className="label">{label}</p>
      <div className="chips" role="group" aria-label={label}>
        {options.map((name) => {
          const on = chosen.includes(name);
          return (
            <button key={name} className="chip" aria-pressed={on} onClick={() => onPick(name)}>
              {multiple && <span aria-hidden="true">{on ? "✓ " : "+ "}</span>}
              {name}
            </button>
          );
        })}
      </div>
    </>
  );
}
