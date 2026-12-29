import Layout from "./Layout.jsx";
import DataTable from "./DataTable.jsx";
import tables from "./generated/tables.json";

const slug = (title) => title.toLowerCase().replaceAll(" ", "-");

export default function DataPage() {
  return (
    <Layout>
      <h1>Food Supply Datasets</h1>
      <p>
        Below are the data tables used to create the visualizations in our article. The data below came from the{" "}
        <a href="https://www.fao.org/home/en" target="_blank" rel="noreferrer">
          Food and Agriculture Organization of the United Nations
        </a>
        , and was separated out, recombined, and cleaned by us, the data team. The specific dataset used was the{" "}
        <a href="https://www.fao.org/faostat/en/#data/FS" target="_blank" rel="noreferrer">
          Suite of Food Security Indicators
        </a>
        , primarily the African and European continental regions (although some visualizations were created from global
        data in the early sections). Although not used in our analysis, a column was added concerning primary colonizing
        power, and African nations with a colonial history were thusly linked to their colonial power; the decisions used
        in determining colonial relationships can be found in the final data table.
      </p>
      {tables.map((t) => (
        <section key={t.title}>
          <h2 id={slug(t.title)}>{t.title}</h2>
          <DataTable columns={t.columns} rows={t.data} label={t.title} />
        </section>
      ))}
    </Layout>
  );
}
