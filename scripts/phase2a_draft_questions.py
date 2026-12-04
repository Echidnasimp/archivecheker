"Encode AI-assisted draft relevance judgments against exact locked French evidence."

import json
from pathlib import Path

from tunisian_archives.chunking import DEFAULT_MANIFEST, load_retrieval, sha256
from tunisian_archives.evaluation import validate_questions

# Per source: six French, two English, two Arabic; pages span the entire work.
JUDGMENTS = {
    "bpt6k112791m": [
        (
            5,
            "fr",
            (
                "Quelle superficie Lanessan attribue-t-il à la Tunisie, par compar"
                "aison avec la France ?"
            ),
            "Avec une superficie",
            "Description géographique chiffrée, attribuée à l’auteur.",
        ),
        (
            35,
            "fr",
            "Comment le déplacement du sable menace-t-il les sources et les palmiers des oasis ?",
            "Le mal est surtout causé",
            "Explication du mécanisme d’ensablement des plantations et sources.",
        ),
        (
            63,
            "fr",
            "Pourquoi l’administration devrait-elle surveiller la récolte de l’alfa ?",
            "Cette plante croît",
            "Le passage décrit la fragilité de la plante lors d’une mauvaise récolte.",
        ),
        (
            93,
            "fr",
            (
                "Selon Lanessan, comment les Européens ont-ils obtenu les terres d"
                "e leurs domaines agricoles ?"
            ),
            "Je m'empresse",
            "Jugement colonial sur achats et concessions; à lire comme une assertion du texte.",
        ),
        (
            121,
            "fr",
            "Quels obstacles Lanessan associe-t-il à l’établissement de la petite propriété ?",
            "Celle-ci, en",
            "Il relie petite propriété, mise en culture et voies de communication.",
        ),
        (
            151,
            "fr",
            (
                "Quel changement la juridiction française aurait-elle apporté au r"
                "ecouvrement des créances ?"
            ),
            "En supprimant cette disposition",
            "Analyse de la contrainte par corps et du recouvrement; assertion de l’auteur.",
        ),
        (
            180,
            "en",
            "Which uses of salt received exceptions or reduced prices under the monopoly?",
            "Le même décret fixe",
            (
                "French evidence describes reduced salt prices for olive salting; "
                "preceding prose discusses fish."
            ),
        ),
        (
            211,
            "en",
            (
                "Why did Lanessan consider Bizerte preferable to Malta for a milit"
                "ary and commercial port?"
            ),
            "Quant",
            "French comparison of the natural harbour and productive hinterland.",
        ),
        (
            240,
            "ar",
            (
                "لماذا يرى الكاتب أن ملتزم الضرائب يسعى إلى الإثراء السريع بدلاً م"
                "ن مراعاة دافع الضريبة؟"
            ),
            "A cela il n'a aucun intérêt",
            "الدليل الفرنسي يربط سلوك الملتزم بقصر مدة عقد الالتزام.",
        ),
        (
            271,
            "ar",
            "ما الإصلاحات المصرفية والنقدية التي يقترحها لانيسان لمواجهة الربا؟",
            "opérer les réformes financières",
            "النص الفرنسي يذكر بنك الإصدار وإصلاح العملة ومحاربة الربا.",
        ),
    ],
    "bpt6k6209312q": [
        (
            11,
            "fr",
            "Quel voyage René demande-t-il à son oncle après avoir obtenu son diplôme ?",
            "— Alors, dit René",
            "Le dialogue expose le projet de voyage en Tunisie.",
        ),
        (
            23,
            "fr",
            "Pourquoi Brieux décrit-il une propriété très morcelée en Kabylie ?",
            "La propriété est donc ici",
            "Il relie densité de population et faible superficie cultivable.",
        ),
        (
            34,
            "fr",
            "D’où les Arabes seraient-ils venus et pourquoi, dans le récit de Brieux ?",
            "Arabes. D'où",
            "Récit historique de l’auteur, sans validation indépendante de ses généralisations.",
        ),
        (
            48,
            "fr",
            "Qu’aurait ordonné la Kahena aux villes et plantations selon ce récit ?",
            "Elle envoya donc",
            (
                "Ordres de destruction racontés par l’auteur; pertinence textuelle"
                ", pas certification historique."
            ),
        ),
        (
            59,
            "fr",
            "Quelle idée sur les premiers canons à Crécy Brieux conteste-t-il ?",
            "Tu crois sans doute",
            "Le passage rejette une affirmation historiographique sur Crécy en 1346.",
        ),
        (
            71,
            "fr",
            "Comment la lettre évoque-t-elle Virgile et l’histoire de Didon ?",
            "P.S. - Puisque",
            "Le post-scriptum présente la découverte de Virgile par le narrateur.",
        ),
        (
            82,
            "en",
            "How does Brieux describe Roman water supply to towns and farms?",
            "Chaque cité",
            "French passage describes captured spring water, aqueducts and reservoirs.",
        ),
        (
            94,
            "en",
            "When did French troops approach Kairouan in the episode recounted by Brieux?",
            "Le 26 octobre 1881",
            "French evidence gives a date and names the generals.",
        ),
        (
            107,
            "ar",
            "كيف تستخدم الكأس المثقوبة لتوزيع مياه الري في توزر؟",
            "Voici en quoi consiste",
            "الدليل الفرنسي يصف الكأس المثقوبة وقياس دور الري بواسطة نفاد الماء.",
        ),
        (
            117,
            "ar",
            "أي فئة من الفرنسيين يحثها الكاتب على الزراعة والاستيطان في خاتمة الكتاب؟",
            "Mais ce sont les cultivateurs",
            "الخاتمة تتوجه إلى المزارعين؛ يحفظ السؤال سياق الدعوة الاستعمارية ولا يتبناها.",
        ),
    ],
    "bpt6k4802281g": [
        (
            17,
            "fr",
            (
                "À quelle période Viollis situe-t-elle son enquête, par rapport au"
                "x événements de fin 1938 ?"
            ),
            "L'enquête que voici",
            "L’introduction date explicitement l’enquête.",
        ),
        (
            40,
            "fr",
            (
                "Quelles concessions de transport le bey aurait-il accordées aux I"
                "taliens et aux Français ?"
            ),
            "Il accordait",
            "Le récit compare les concessions ferroviaires et portuaires.",
        ),
        (
            62,
            "fr",
            "Quel contrôle Kastally réclame-t-il sur les caïds et les cheikhs ?",
            "nous demandons instamment",
            "Le dialogue dénonce les abus envers les paysans et demande un contrôle.",
        ),
        (
            83,
            "fr",
            "Quelles régions Viollis cite-t-elle comme soumises à l’état de siège ?",
            "ceux de Tunis",
            "L’énumération donne Tunis, Sousse et Grombalia.",
        ),
        (
            105,
            "fr",
            (
                "Comment le vice-consul d’Italie conteste-t-il les chiffres de pop"
                "ulation italienne ?"
            ),
            "— Les statistiques",
            "Le texte oppose le chiffre français à l’estimation italienne.",
        ),
        (
            127,
            "fr",
            "Quel rôle Viollis attribue-t-elle à Radio-Bari dans la propagande italienne ?",
            "Car Radio-Bari",
            "Elle décrit la création et l’action impérialiste du poste radiophonique.",
        ),
        (
            149,
            "en",
            (
                "How does Viollis question the motives of early colonists who clai"
                "med to bring prosperity?"
            ),
            "Réfléchissons pourtant",
            "French passage contrasts philanthropy with personal profit.",
        ),
        (
            170,
            "en",
            (
                "How did subcontractors take advantage of workers through fixed-pr"
                "ice labour contracts?"
            ),
            "Les tâcherons sont",
            "French evidence defines the intermediary arrangement between employer and worker.",
        ),
        (
            192,
            "ar",
            "لماذا تتساءل فيوليس عن تجهيز المستشفى للجراحة قبل صدام المتلوي؟",
            "Comment se fait-il",
            "الدليل الفرنسي يطرح مسألة الاستعداد الطبي المسبق وسابق العلم بالإصابات.",
        ),
        (
            214,
            "ar",
            "ما الأسماء السياسية التي تذكرها فيوليس في ختام دعوتها إلى التسامح؟",
            "Tahar Sfar",
            "النص الفرنسي يسمي شخصيات منها الطاهر صفر والبحري قيقة والحبيب بورقيبة.",
        ),
    ],
}


def main():
    _, pages, _ = load_retrieval()
    by_page = {(p["document_ark"], p["physical_page"]): p for p in pages}
    questions = []
    for ark, judgments in JUDGMENTS.items():
        for i, (number, language, query, anchor, rationale) in enumerate(judgments, 1):
            page = by_page[ark, number]
            text = page["index_text"]
            start = text.index(anchor)
            # Exact source slice; preserve OCR, line breaks and uncertainty verbatim.
            end = min(len(text), start + 320)
            if end < len(text):
                boundary = text.rfind(" ", start + 200, end)
                end = boundary if boundary >= start + 200 else end
            questions.append(
                {
                    "question_id": f"draft1-{ark}-{i:02d}",
                    "language": language,
                    "query": query,
                    "document_ark": ark,
                    "physical_page": number,
                    "relevant_pages": [f"{ark}/f{number}"],
                    "supporting_excerpt": text[start:end],
                    "support_char_start": start,
                    "support_char_end": end,
                    "source_page_text_sha256": sha256(text.encode()),
                    **{
                        k: page[k]
                        for k in [
                            "title",
                            "authors",
                            "publication_year",
                            "source_url",
                            "printed_page_label",
                        ]
                    },
                    "rationale": rationale,
                    "review_status": "pending_owner_review",
                }
            )
    dataset = {
        "dataset_version": "2a.draft1",
        "authorship": "AI-assisted; pending owner review",
        "manifest_sha256": sha256(DEFAULT_MANIFEST.read_bytes()),
        "scope": (
            "Supported French excerpts with multilingual queries; one positive"
            " page per question, other relevant pages may be unjudged."
        ),
        "questions": questions,
    }
    validate_questions(dataset)
    target = Path("data/evaluation/questions_v1.json")
    if target.exists():
        raise ValueError("Preserve an existing evaluation draft; create a new version")
    target.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n")
    print("Wrote 30 source-bound draft questions, pending owner review.")


if __name__ == "__main__":
    main()
