startListings({
    endpoint: "/api/roommates",

    createHeading: "Create a roommate profile",

    fields: [
        "title",
        "description",
        "interests",
        "sleep_schedule",
        "cleanliness",
        "noise_preference",
        "guest_preference",
        "listing_type",
        "location",
        "rent",
        "move_in_date"
    ],

    title: item => item.title,

    details: item => [
        item.listing_type,
        `Location: ${item.location}`,
        `Monthly budget: $${item.rent.toLocaleString("en-US")}`
    ],

    renderExtra: (card, item) => {

        function add(parent, tag, text, className){
            const element = document.createElement(tag);

            element.textContent = text;

            if(className){
                element.className = className;
            }

            parent.appendChild(element);

            return element;
        }

        // Student information
        const student = document.createElement("div");
        student.className = "roommate-student";

        add(student, "strong", item.username);

        const academicInfo = [
            item.major,
            item.graduation_year
                ? `Class of ${item.graduation_year}`
                : null
        ].filter(Boolean).join(" · ");

        if(academicInfo){
            add(student, "p", academicInfo, "roommate-academic");
        }

        card.appendChild(student);

        // Compatibility score
        if(item.is_owner){
            add(
                card,
                "div",
                "Your roommate profile",
                "roommate-own-profile"
            );
        }
        else if(Number.isFinite(item.compatibility)){
            const match = document.createElement("div");
            match.className = "roommate-match";

            add(
                match,
                "strong",
                `${item.compatibility}% compatibility`
            );

            const track = document.createElement("div");
            track.className = "roommate-match-track";

            const fill = document.createElement("div");
            fill.className = "roommate-match-fill";

            fill.style.width =
                `${Math.max(0, Math.min(100, item.compatibility))}%`;

            track.appendChild(fill);
            match.appendChild(track);
            card.appendChild(match);
        }
        else{
            add(
                card,
                "p",
                "Compatibility score unavailable.",
                "roommate-academic"
            );
        }

        // Interest tags
        add(card, "h4", "Interests");

        const tags = document.createElement("div");
        tags.className = "roommate-tags";

        const interests = (item.interests || "")
            .split(",")
            .map(interest => interest.trim())
            .filter(Boolean);

        const shared = new Set(
            (item.shared_interests || [])
                .map(interest => interest.toLowerCase())
        );

        for(const interest of interests){
            const isShared = shared.has(
                interest.toLowerCase()
            );

            add(
                tags,
                "span",
                isShared ? `✓ ${interest}` : interest,
                isShared
                    ? "roommate-tag shared-interest"
                    : "roommate-tag"
            );
        }

        if(interests.length === 0){
            add(tags, "span", "Not specified");
        }

        card.appendChild(tags);

        // Shared interests
        if(shared.size > 0){
            add(
                card,
                "p",
                `${shared.size} shared interest${shared.size === 1 ? "" : "s"}`,
                "roommate-shared-count"
            );
        }

        // Lifestyle preferences
        add(card, "h4", "Lifestyle");

        const lifestyle = document.createElement("div");
        lifestyle.className = "roommate-lifestyle";

        const preferences = [
            ["Sleep schedule", item.sleep_schedule],
            ["Cleanliness", item.cleanliness],
            ["Noise preference", item.noise_preference],
            ["Guests", item.guest_preference]
        ];

        for(const [label, value] of preferences){
            const preference = document.createElement("div");

            preference.className = "roommate-preference";

            add(preference, "small", label);
            add(preference, "strong", value || "Not specified");

            lifestyle.appendChild(preference);
        }

        card.appendChild(lifestyle);

        if(item.move_in_date){
            add(
                card,
                "p",
                `Move-in date: ${item.move_in_date}`
            );
        }
    }
});