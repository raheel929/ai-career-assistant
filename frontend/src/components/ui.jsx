import { forwardRef } from "react";

const buttonVariants = {
  default: "button-default",
  secondary: "button-secondary",
  outline: "button-outline",
  destructive: "button-destructive",
  ghost: "button-ghost",
  link: "button-link",
};

export const Button = forwardRef(function Button(
  { variant = "default", size = "default", className = "", type = "button", ...props },
  ref,
) {
  return (
    <button
      ref={ref}
      type={type}
      className={`button ${buttonVariants[variant] || buttonVariants.default} button-${size} ${className}`.trim()}
      {...props}
    />
  );
});

export function Card({ className = "", ...props }) {
  return <section className={`card ${className}`.trim()} {...props} />;
}

export function CardHeader({ className = "", ...props }) {
  return <div className={`card-header ${className}`.trim()} {...props} />;
}

export function CardTitle({ className = "", ...props }) {
  return <h2 className={`card-title ${className}`.trim()} {...props} />;
}

export function CardDescription({ className = "", ...props }) {
  return <p className={`card-description ${className}`.trim()} {...props} />;
}

export function CardContent({ className = "", ...props }) {
  return <div className={`card-content ${className}`.trim()} {...props} />;
}

export function Input({ className = "", ...props }) {
  return <input className={`input ${className}`.trim()} {...props} />;
}

export function Textarea({ className = "", ...props }) {
  return <textarea className={`textarea ${className}`.trim()} {...props} />;
}

export function Label({ className = "", ...props }) {
  return <label className={`label ${className}`.trim()} {...props} />;
}

export function Badge({ variant = "default", className = "", ...props }) {
  return (
    <span className={`badge badge-${variant} ${className}`.trim()} {...props} />
  );
}

export function Progress({ value = 0, className = "", ...props }) {
  const progress = Math.max(0, Math.min(100, Number(value) || 0));

  return (
    <div
      className={`progress ${className}`.trim()}
      role="progressbar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={progress}
      {...props}
    >
      <div className="progress-indicator" style={{ width: `${progress}%` }} />
    </div>
  );
}
