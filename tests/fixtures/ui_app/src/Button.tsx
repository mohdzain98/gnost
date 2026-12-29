import * as Dialog from "@radix-ui/react-dialog";
import { cva } from "class-variance-authority";
import { cn } from "@/lib/utils";

const variants = cva("inline-flex items-center rounded-md text-sm font-medium", {
  variants: { size: { sm: "h-8 px-3", lg: "h-10 px-8" } },
});

export function Button({ className, size }: { className?: string; size: "sm" | "lg" }) {
  return (
    <Dialog.Root>
      <button className={cn(variants({ size }), "bg-primary text-primary-foreground hover:bg-primary/90", className)}>
        Go
      </button>
      <div className="flex flex-col gap-4 p-4 md:flex-row md:gap-6 dark:bg-background">
        <p className="text-muted-foreground text-sm">Hi</p>
      </div>
    </Dialog.Root>
  );
}
