import xml.etree.ElementTree as ET

NS = {
    "atom": "http://www.w3.org/2005/Atom"
}

xml_data = """
<feed xmlns="http://www.w3.org/2005/Atom">
    <entry>
        <id>https://arxiv.org/abs/2611.12345v1</id>
        <title>Spatial Reasoning in MLLMs</title>
        <summary>This paper studies spatial reasoning.</summary>
        <published>2026-11-01T10:00:00Z</published>

        <author>
            <name>Author A</name>
        </author>

        <author>
            <name>Author B</name>
        </author>
    </entry>
</feed>
"""

root = ET.fromstring(xml_data)

entries = root.findall("atom:entry", NS)

for entry in entries:

    title = entry.findtext("atom:title", namespaces=NS)

    abstract = entry.findtext("atom:summary", namespaces=NS)

    published = entry.findtext("atom:published", namespaces=NS)

    url = entry.findtext("atom:id", namespaces=NS)

    authors = [
        author.text
        for author in entry.findall("atom:author/atom:name", NS)
    ]

    print("标题：", title)
    print("摘要：", abstract)
    print("发表时间：", published)
    print("链接：", url)
    print("作者：", authors)