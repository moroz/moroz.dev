<script lang="ts">
  interface Props {
    since: Temporal.PlainDateLike;
  }

  const { since: startDate }: Props = $props();

  const today = Temporal.Now.zonedDateTimeISO().toPlainDate();
  const since = today.since(startDate, { largestUnit: "years" });

  const formatPluralized = (n: number, unit: string) => {
    switch (n) {
      case 0:
        return "";
      case 1:
        return `1 ${unit}`;
      default:
        return `${n} ${unit}s`;
    }
  };

  const segments = [
    formatPluralized(since.years, "year"),
    formatPluralized(since.months, "month"),
    formatPluralized(since.days, "day"),
  ].filter(Boolean);
</script>

{new Intl.ListFormat("en-US", { style: "long", type: "conjunction" }).format(
  segments,
)}
