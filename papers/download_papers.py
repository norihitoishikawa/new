#!/usr/bin/env python3
import os
import time
import json
import re
import urllib.request
import urllib.parse
import urllib.error

PAPERS_DIR = "/home/user/new/papers"
os.makedirs(PAPERS_DIR, exist_ok=True)

PAPERS = [
    {"author": "Agrawal, A., & Cockburn, I.", "year": 2003, "title": "The anchor tenant hypothesis: Exploring the role of large, local, R&D-intensive firms in regional innovation systems"},
    {"author": "Becattini, G.", "year": 1990, "title": "The Marshallian industrial district as a socio-economic notion"},
    {"author": "Beebe, C. W., Haque, F., Jarvis, C., Kenney, M., & Patton, D. J.", "year": 2013, "title": "Identity creation and cluster construction: The case of the Paso Robles wine region"},
    {"author": "Boschma, R. A.", "year": 2005, "title": "Proximity and innovation: A critical assessment"},
    {"author": "Braun, V., & Clarke, V.", "year": 2006, "title": "Using thematic analysis in psychology"},
    {"author": "Buenstorf, G., & Klepper, S.", "year": 2009, "title": "Heritage and agglomeration: The Akron tyre cluster revisited"},
    {"author": "Chiffoleau, Y., & Touzard, J. M.", "year": 2014, "title": "Understanding local innovation systems through the lens of sociotechnical regimes"},
    {"author": "Colombelli, A., Krafft, J., & Quatraro, F.", "year": 2014, "title": "The emergence of new technology-based sectors in European regions: A proximity-based analysis of nanotechnology"},
    {"author": "Dana, L.-P., & Winstone, K. E.", "year": 2008, "title": "Wine cluster formation in New Zealand: Operation, evolution and impact"},
    {"author": "Dana, L.-P., Granata, J., Lasch, F., & Carnaby, A.", "year": 2013, "title": "The evolution of co-opetition in the Waipara wine cluster of New Zealand"},
    {"author": "Feldman, M., Francis, J., & Bercovitz, J.", "year": 2005, "title": "Creating a cluster while building a firm: Entrepreneurs and the formation of industrial clusters"},
    {"author": "Giuliani, E.", "year": 2007, "title": "The selective nature of knowledge networks in clusters: Evidence from the wine industry"},
    {"author": "Golicic, S. L., Flint, D. J., & Manrodt, K.", "year": 2017, "title": "The role of relationship management in the development of wine clusters"},
    {"author": "Isenberg, D. J.", "year": 2010, "title": "How to start an entrepreneurial revolution"},
    {"author": "Klepper, S.", "year": 2007, "title": "Disagreements, spinoffs, and the evolution of Detroit as the capital of the U.S. automobile industry"},
    {"author": "Kumar, M., Pullman, M., Bouzdine-Chameeva, T., & Rodrigues, V. S.", "year": 2022, "title": "The role of the hub-firm in developing innovation capabilities: Considering the French wine industry cluster from a resource orchestration lens"},
    {"author": "Mack, E. A., & Mayer, H.", "year": 2016, "title": "The evolutionary dynamics of entrepreneurial ecosystems"},
    {"author": "Markusen, A.", "year": 1996, "title": "Sticky places in slippery space: A typology of industrial districts"},
    {"author": "Malterud, K., Siersma, V. D., & Guassora, A. D.", "year": 2016, "title": "Sample size in qualitative interview studies: Guided by information power"},
    {"author": "Henkel, J.", "year": 2006, "title": "Selective revealing in open innovation processes: The case of embedded Linux"},
    {"author": "Marshall, A.", "year": 1890, "title": "Principles of Economics"},
    {"author": "Martin, R., & Sunley, P.", "year": 2003, "title": "Deconstructing clusters: Chaotic concept or policy panacea?"},
    {"author": "Merton, R. K.", "year": 1968, "title": "Social Theory and Social Structure"},
    {"author": "Motoyama, Y.", "year": 2008, "title": "What was new about the cluster theory? What could it answer and what could it not answer?"},
    {"author": "Navis, C., & Glynn, M. A.", "year": 2010, "title": "How new market categories emerge: Temporal dynamics of legitimacy, identity, and entrepreneurship in satellite radio, 1990-2005"},
    {"author": "Niosi, J., & Zhegu, M.", "year": 2010, "title": "Anchor tenants and regional innovation systems: The aircraft industry"},
    {"author": "Piore, M. J., & Sabel, C. F.", "year": 1984, "title": "The second industrial divide: Possibilities for prosperity"},
    {"author": "Porter, M. E.", "year": 1990, "title": "The Competitive Advantage of Nations"},
    {"author": "Porter, M. E.", "year": 1998, "title": "Clusters and the new economics of competition"},
    {"author": "Ritala, P., & Hurmelinna-Laukkanen, P.", "year": 2009, "title": "What's in it for me? Creating and appropriating value in innovation-related coopetition"},
    {"author": "Spigel, B.", "year": 2017, "title": "The relational organization of entrepreneurial ecosystems"},
    {"author": "Stam, E.", "year": 2015, "title": "Entrepreneurial ecosystems and regional policy: A sympathetic critique"},
    {"author": "Stam, E., & van de Ven, A.", "year": 2021, "title": "Entrepreneurial ecosystem elements"},
    {"author": "Suchman, M. C.", "year": 1995, "title": "Managing legitimacy: Strategic and institutional approaches"},
    {"author": "Taplin, I. M.", "year": 2012, "title": "Inertia and change in a late-developing wine region: The case of North Carolina"},
    {"author": "Wolfe, D. A., & Gertler, M. S.", "year": 2004, "title": "Clusters from the inside and outside: Local dynamics and global linkages"},
    {"author": "Zimmerman, M. A., & Zeitz, G. J.", "year": 2002, "title": "Beyond survival: Achieving new venture growth by building legitimacy"},
]

def safe_filename(title, author, year):
    first_author = author.split(",")[0].strip()
    name = f"{first_author}_{year}_{title[:60]}"
    return re.sub(r'[^\w\s-]', '', name).strip().replace(' ', '_') + ".pdf"

def search_semantic_scholar(title, author, year):
    query = urllib.parse.quote(title)
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={query}&fields=openAccessPdf,title,authors,year&limit=5"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
        papers = data.get("data", [])
        for paper in papers:
            p_year = paper.get("year")
            p_title = (paper.get("title") or "").lower()
            if p_year == year and title.lower()[:30] in p_title:
                pdf_info = paper.get("openAccessPdf")
                if pdf_info and pdf_info.get("url"):
                    return pdf_info["url"]
        # Relaxed match: just title match
        for paper in papers:
            p_title = (paper.get("title") or "").lower()
            if title.lower()[:30] in p_title:
                pdf_info = paper.get("openAccessPdf")
                if pdf_info and pdf_info.get("url"):
                    return pdf_info["url"]
    except Exception as e:
        print(f"  Semantic Scholar error: {e}")
    return None

def download_pdf(url, filepath):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read()
        if content[:4] == b'%PDF':
            with open(filepath, 'wb') as f:
                f.write(content)
            return True
        else:
            print(f"  Not a PDF (got {len(content)} bytes, starts with {content[:20]})")
            return False
    except Exception as e:
        print(f"  Download error: {e}")
        return False

results = {"downloaded": [], "not_found": []}

for i, paper in enumerate(PAPERS):
    title = paper["title"]
    author = paper["author"]
    year = paper["year"]
    print(f"\n[{i+1}/{len(PAPERS)}] {author} ({year})")
    print(f"  Title: {title[:70]}...")

    filename = safe_filename(title, author, year)
    filepath = os.path.join(PAPERS_DIR, filename)

    if os.path.exists(filepath):
        print(f"  Already exists: {filename}")
        results["downloaded"].append({"title": title, "file": filename})
        continue

    pdf_url = search_semantic_scholar(title, author, year)

    if pdf_url:
        print(f"  Found PDF: {pdf_url[:80]}")
        success = download_pdf(pdf_url, filepath)
        if success:
            size = os.path.getsize(filepath)
            print(f"  Downloaded: {filename} ({size:,} bytes)")
            results["downloaded"].append({"title": title, "file": filename, "url": pdf_url})
        else:
            print(f"  Download failed")
            results["not_found"].append({"title": title, "reason": "download_failed", "url": pdf_url})
    else:
        print(f"  No open access PDF found")
        results["not_found"].append({"title": title, "reason": "no_oa_pdf"})

    time.sleep(1)

print("\n" + "="*60)
print(f"SUMMARY: {len(results['downloaded'])} downloaded, {len(results['not_found'])} not found")
print("\nNot found:")
for p in results["not_found"]:
    print(f"  - {p['title'][:70]} ({p['reason']})")

with open(os.path.join(PAPERS_DIR, "download_results.json"), "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
