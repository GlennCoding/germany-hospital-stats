"use client";

import { AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

interface QueryErrorProps {
  message?: string;
  onRetry?: () => void;
}

export function QueryError({ message, onRetry }: QueryErrorProps) {
  return (
    <div className="flex items-start gap-2.5 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-3 text-sm text-destructive">
      <AlertCircle className="mt-0.5 size-4 shrink-0" />
      <div className="min-w-0 flex-1">
        <p className="font-medium">Daten konnten nicht geladen werden.</p>
        {message && (
          <p className="mt-1 break-words text-xs text-destructive/80">{message}</p>
        )}
      </div>
      {onRetry && (
        <Button
          type="button"
          size="sm"
          variant="outline"
          className="h-7 shrink-0 px-2 text-xs"
          onClick={onRetry}
        >
          Erneut versuchen
        </Button>
      )}
    </div>
  );
}
