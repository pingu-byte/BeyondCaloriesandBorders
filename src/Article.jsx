import Markdown from "react-markdown";
import rehypeSlug from "rehype-slug";
import text from "./article.md?raw";
import Chart from "./Chart.jsx";
import Layout from "./Layout.jsx";

const WORLD_BANK =
  "?end=2020&indicators=NV.AGR.TOTL.ZS&locations=AO&start=2000&view=chart";

function WorldBank() {
  return (
    <figure className="worldbank">
      <iframe
        title="World Bank: agriculture, forestry, and fishing, share of GDP, Angola"
        src={`https://data.worldbank.org/share/widget${WORLD_BANK}`}
        width="450"
        height="300"
        loading="lazy"
      />
      <figcaption>
        Not loading?{" "}
        <a href="https://www.worldbank.org/en/news/immersive-story/2025/07/17/food-at-a-crossroads" target="_blank" rel="noreferrer">
          Open this graph on the World Bank site
        </a>
      </figcaption>
    </figure>
  );
}

// article.md marks where each chart goes with a line such as [[chart:gender]]
const parts = text.split(/^\[\[(.+?)\]\]$/m);

const components = {
  a: ({ node, ...props }) => <a target="_blank" rel="noreferrer" {...props} />,
};

export default function Article() {
  return (
    <Layout>
      <h1>Food Insecurity: A Trek Through Data</h1>
      <div className="byline">
        <span>Author</span>
        Hannah Kim, Irene Tait, Tori Edmunds, Parsa Keyvani
      </div>
      {parts.map((part, i) => {
        if (i % 2 === 0) {
          return <Markdown key={i} rehypePlugins={[rehypeSlug]} components={components}>{part}</Markdown>;
        }
        return part === "worldbank" ? <WorldBank key={i} /> : <Chart key={i} name={part.replace("chart:", "")} />;
      })}
    </Layout>
  );
}
