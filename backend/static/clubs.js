startListings({
    endpoint: "/api/clubs",
    createHeading: "Create a club listing",
    fields: [
        "name",
        "category",
        "meeting",
        "contact",
        "description"
    ],
    title: item => item.name,
    details: item => [
        `Category: ${item.category}`,
        `Meeting: ${item.meeting}`,
        `Contact: ${item.contact}`
    ]
});